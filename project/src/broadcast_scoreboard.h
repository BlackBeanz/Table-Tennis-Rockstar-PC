#pragma once
#include <cstdint>
#include <rex/ui/imgui_dialog.h>

struct PPCContext;
namespace tabletennis::broadcast {
void SetEnabled(bool enabled);
void MarkGameplay();
void ObserveHud(PPCContext& ctx, uint8_t* base);
class Overlay final : public rex::ui::ImGuiDialog {
 public:
  explicit Overlay(rex::ui::ImGuiDrawer* drawer);
  ~Overlay() override;
 private:
  void OnDraw(ImGuiIO& io) override;
};
}
