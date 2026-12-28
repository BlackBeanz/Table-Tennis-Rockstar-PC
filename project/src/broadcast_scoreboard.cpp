#include "generated/default/tabletennis_init.h"
#include "broadcast_scoreboard.h"
#include "broadcast_model.h"
#include "achievement_ui.h"
#include "photo_mode.h"
#include "pc_settings.h"
#include "frame_pacer.h"
#include <rex/logging.h>
#include <imgui.h>
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstring>
#include <mutex>

namespace tabletennis::broadcast {
namespace {
using Clock = std::chrono::steady_clock;
int64_t NowMs() {
  return std::chrono::duration_cast<std::chrono::milliseconds>(Clock::now().time_since_epoch()).count();
}
std::atomic<bool> enabled{false};
std::atomic<int64_t> heartbeat{0};
std::atomic<uint64_t> epoch{0};
std::mutex lock;
Sample latest;
int64_t last_sample=0;
uint32_t last_movie=0;
bool has_log=false;
thread_local bool probing=false;

// Same guest getter and private stack workspace used by pc::CheckQuit.
// New names are from the supplied HUD resource, not guessed guest addresses.
// Never write to a returned Flash slot; only the copied guest scratch stack is used.
Scalar Read(PPCContext& ctx,uint8_t* base,const char* key) {
  PPCContext call=ctx;
  call.r1.u32-=512;
  REX_STORE_U32(call.r1.u32,ctx.r1.u32);
  const auto name=call.r1.u32+128;
  std::memcpy(base+name,key,std::strlen(key)+1);
  call.r3.u64=ctx.r3.u32; call.r4.u64=name;
  sub_823F9280(call,base);
  const uint32_t slot=call.r3.u32;
  if(!slot) return {};
  const auto type=REX_LOAD_U32(slot+4);
  return {int(type),type==3?int32_t(REX_LOAD_U32(slot)):-1};
}
bool Same(Scalar a,Scalar b) {return a.type==b.type && a.value==b.value;}
bool Same(const Sample& a,const Sample& b) {
  return Same(a.p1,b.p1)&&Same(a.p2,b.p2)&&Same(a.match_scores,b.match_scores)&&
    Same(a.games_per_match,b.games_per_match)&&Same(a.server,b.server)&&Same(a.mode,b.mode)&&
    Same(a.game_point,b.game_point)&&Same(a.match_point,b.match_point);
}
}
void SetEnabled(bool on) {
  enabled.store(false); epoch.fetch_add(1);
  {std::lock_guard guard(lock); latest={}; last_sample=0;last_movie=0;has_log=false;}
  enabled.store(on);
  REXLOG_INFO("PONG_UI: {} (legacy HUD retained)",on?"experimental live probe ON":"classic");
}
void MarkGameplay() {if(enabled.load(std::memory_order_relaxed)) heartbeat.store(NowMs(),std::memory_order_relaxed);}
void ObserveHud(PPCContext& ctx,uint8_t* base) {
  if(!enabled.load()||probing||!ctx.r3.u32||!ctx.r4.u32||ctx.r1.u32<512) return;
  const auto now=NowMs();
  if(!Fresh(now,heartbeat.load(std::memory_order_relaxed))) return;
  // This exact marker is already used by photo mode. It can also occur in training;
  // the two required integer score fields below must actually exist.
  if(std::memcmp(base+ctx.r4.u32,"ServeMeterX",sizeof("ServeMeterX"))!=0) return;
  const auto generation=epoch.load();
  const auto movie=ctx.r3.u32;
  {
    std::lock_guard guard(lock);
    if(movie==last_movie && last_sample && now-last_sample<100) return;
  }
  struct Guard {Guard(){probing=true;} ~Guard(){probing=false;}} guard;
  Sample s;
  s.p1=Read(ctx,base,"player1Score");
  s.p2=Read(ctx,base,"player2Score");
  s.match_scores=Read(ctx,base,"iMatchScores");
  s.games_per_match=Read(ctx,base,"gamesPerMatch");
  s.server=Read(ctx,base,"iCurrServer");
  s.mode=Read(ctx,base,"HUDToggle");
  s.game_point=Read(ctx,base,"iGamePoint");
  s.match_point=Read(ctx,base,"iMatchPoint");
  std::lock_guard held(lock);
  if(!enabled.load()||generation!=epoch.load()) return;
  if(!has_log||movie!=last_movie||!Same(s,latest)) {
    REXLOG_INFO("PONG_UI: valid={} p1={}/{} p2={}/{} matchScores={}/{} gamesPerMatch={}/{} server={}/{} hud={}/{} gamePoint={}/{} matchPoint={}/{}",
      s.valid(),s.p1.type,s.p1.value,s.p2.type,s.p2.value,s.match_scores.type,s.match_scores.value,
      s.games_per_match.type,s.games_per_match.value,s.server.type,s.server.value,s.mode.type,s.mode.value,
      s.game_point.type,s.game_point.value,s.match_point.type,s.match_point.value);
    has_log=true;
  }
  latest=s;last_sample=now;last_movie=movie;
}
Overlay::Overlay(rex::ui::ImGuiDrawer* drawer):rex::ui::ImGuiDialog(drawer) {
  pacing::SetUiActive(true);SetEnabled(true);
}
Overlay::~Overlay() {SetEnabled(false);pacing::SetUiActive(false);}
void Overlay::OnDraw(ImGuiIO& io) {
  if(!enabled.load()||photo::Active()||pc_settings::IsOpen()||achievement_ui::IsPanelOpen()) return;
  const auto now=NowMs();
  if(!Fresh(now,heartbeat.load(std::memory_order_relaxed),200)) return;
  Sample s;
  {std::lock_guard guard(lock);if(!Fresh(now,last_sample)||!latest.valid())return;s=latest;}
  const auto pos=ScoreLayout(io.DisplaySize.x,io.DisplaySize.y);
  if(pos.scale<=0)return;
  const float scale=pos.scale;
  auto at=[&](float x,float y){return ImVec2(pos.x+x*scale,pos.y+y*scale);};
  auto* dl=ImGui::GetForegroundDrawList();
  auto box=[&](float x,float y,float w,float h,ImU32 c){dl->AddRectFilled(at(x,y),at(x+w,y+h),c);};
  auto text=[&](float x,float y,float size,ImU32 c,const char* t,bool heavy=false){
    dl->AddText(heavy?achievement_ui::HeadlineFont(size*scale):achievement_ui::BodyFont(),size*scale,at(x,y),c,t);
  };
  const auto white=IM_COL32(244,248,250,255),dim=IM_COL32(170,190,201,255);
  box(0,0,272,124,IM_COL32(12,23,34,240));
  box(0,0,272,26,IM_COL32(29,77,102,255));
  box(0,0,4,124,IM_COL32(58,204,192,255));
  text(12,5,15,white,"PROJECT PONG");
  text(206,5,13,white,"LIVE LAB");
  text(12,30,10,dim,"PLAYER");
  text(222,30,10,dim,"POINTS");
  for(int i=0;i<2;i++){
    const float y=45+i*37.f;
    box(5,y,212,34,i?IM_COL32(29,42,55,255):IM_COL32(22,34,46,255));
    box(218,y,48,34,IM_COL32(236,244,246,255));
    text(12,y+7,18,white,i?"PLAYER 2":"PLAYER 1",true);
    char number[8];std::snprintf(number,sizeof(number),"%d",i?s.p2.value:s.p1.value);
    auto* font=achievement_ui::HeadlineFont(24*scale);
    float tw=font->CalcTextSizeA(24*scale,1000,0,number).x/scale;
    text(242-tw/2,y+3,24,IM_COL32(12,23,34,255),number,true);
  }
}
}
