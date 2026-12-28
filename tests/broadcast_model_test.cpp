#include "../project/src/broadcast_model.h"
#include <cassert>
#include <iostream>
using namespace tabletennis::broadcast;
int main() {
  Sample s;
  assert(!s.valid());
  s.p1={3,0};s.p2={3,0};assert(s.valid());
  s.p1={3,16};s.p2={3,15};assert(s.valid()); // extended/deuce scores
  s.p1={2,12};assert(!s.valid());
  s.p1={3,-1};assert(!s.valid());
  s.p1={3,1000};assert(!s.valid());
  assert(!Fresh(500,0));assert(Fresh(500,100));assert(!Fresh(501,100));
  assert(!Fresh(100,101));
  for(auto [w,h]: {std::pair{1920.f,1080.f},{3440.f,1440.f},{2560.f,1080.f},
                   {3840.f,2160.f},{1280.f,720.f},{1024.f,768.f},{5120.f,1440.f}}) {
    auto p=ScoreLayout(w,h);
    assert(p.scale>0 && p.x>=0 && p.y>=0);
    assert(p.x+272*p.scale<=w && p.y+124*p.scale<=h);
    const float safeW=std::min(w,h*16.f/9.f);
    assert(p.x>=(w-safeW)*.5f && p.x+272*p.scale<=(w+safeW)*.5f);
    std::cout<<w<<"x"<<h<<": x="<<p.x<<" y="<<p.y<<" s="<<p.scale<<"\n";
  }
  assert(!ScoreLayout(0,1080).scale);
  std::cout<<"PASS: live-value validation, freshness, safe-area layout\n";
}
