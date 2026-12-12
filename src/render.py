"""Pygame rendering: world view, control panel with buttons, graphs.

The world is composed with numpy and blitted once per frame (fast at
128x128). Window size adapts to the screen.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence

import numpy as np
import pygame

from src.world import WOOD, ROOT, LEAF, NEEDLE, SOILS, MIXED, World

SKY_TOP = np.array([110, 160, 215], dtype=np.float32)
SKY_BOTTOM = np.array([200, 225, 240], dtype=np.float32)
WOOD_RGB = (95, 60, 30)
ROOT_RGB = (10, 10, 10)
SEED_RGB = (255, 255, 255)

PANEL_W = 230
MARGIN = 8
BTN_H = 26
LINE_H = 19
PANEL_MIN_H = 660
BRUSH_LABELS = ["L", "S", "C", "R", "M"]  # loam sand clay rock mixed
#: (stats key, title, color, scale) for the graph view (3 rows x 2)
CHARTS = [("population", "Population", (110, 220, 110), 1),
          ("species", "Species", (110, 170, 255), 1),
          ("gene_height", "Height gene", (230, 180, 90), 1),
          ("needle_share", "Needles %", (90, 200, 170), 100),
          ("root_depth", "Root depth (real)", (200, 200, 200), 1),
          ("root_cells", "Root cells / plant", (220, 120, 220), 1)]


@dataclass
class Button:
    """Clickable panel button; `action` is reported by handle_events."""
    rect: pygame.Rect
    label: str
    action: str


class SimulationRenderer:
    """Draws the simulation and translates input into action strings."""

    def __init__(self, grid_height: int = 128, grid_width: int = 128,
                 fps: int = 60, cell_size: Optional[int] = None,
                 ground_y: Optional[int] = None):
        pygame.init()
        self.grid_height = grid_height
        self.grid_width = grid_width
        self.target_fps = fps
        self.ground_y = ground_y if ground_y is not None else int(grid_height * 0.8)
        self.cell_size = cell_size or self._auto_cell_size()

        self.grid_px_w = grid_width * self.cell_size
        self.grid_px_h = grid_height * self.cell_size
        self.window_width = MARGIN * 3 + self.grid_px_w + PANEL_W
        self.window_height = MARGIN * 2 + max(self.grid_px_h, PANEL_MIN_H)
        self.screen = pygame.display.set_mode((self.window_width, self.window_height))
        pygame.display.set_caption("Tree Evolution Simulation")

        self.font = pygame.font.Font(None, 20)
        self.font_big = pygame.font.Font(None, 26)
        self.clock = pygame.time.Clock()
        self.fps_actual = 0.0

        self.grid_rect = pygame.Rect(MARGIN, MARGIN, self.grid_px_w, self.grid_px_h)
        self.panel_rect = pygame.Rect(self.grid_rect.right + MARGIN, MARGIN,
                                      PANEL_W, self.window_height - 2 * MARGIN)
        self._small = pygame.Surface((grid_width, grid_height))
        self._bg = None
        self._bg_version = -1
        self.buttons: List[Button] = []
        self._layout_buttons()

    # ---- layout ------------------------------------------------------
    def _auto_cell_size(self) -> int:
        """Largest cell size (1..6 px) that fits the current display."""
        info = pygame.display.Info()
        if info.current_w <= 0 or info.current_h <= 0:
            return 4
        fit_h = (info.current_h - 140) // self.grid_height
        fit_w = (info.current_w - PANEL_W - 60) // self.grid_width
        return max(1, min(6, fit_h, fit_w))

    def _layout_buttons(self) -> None:
        x0 = self.panel_rect.x + 10
        w = self.panel_rect.w - 20
        y = self.panel_rect.y + 12 * LINE_H + 8
        small = 30
        self.control_rows_y = {}

        def row_pm(name: str) -> None:
            nonlocal y
            self.control_rows_y[name] = y
            self.buttons.append(Button(pygame.Rect(x0 + w - 2 * small - 4, y, small, BTN_H),
                                       "-", name + "_down"))
            self.buttons.append(Button(pygame.Rect(x0 + w - small, y, small, BTN_H),
                                       "+", name + "_up"))
            y += BTN_H + 5

        def row_btn(label: str, action: str) -> None:
            nonlocal y
            self.buttons.append(Button(pygame.Rect(x0, y, w, BTN_H), label, action))
            y += BTN_H + 5

        row_btn("Pause / Run  [Space]", "pause")
        for name in ("speed", "mut_birth", "mut_growth", "rain"):
            row_pm(name)
        self.control_rows_y["brush"] = y
        bw = 26
        for i, lab in enumerate(BRUSH_LABELS):
            bx = x0 + w - (len(BRUSH_LABELS) - i) * (bw + 3) + 3
            self.buttons.append(Button(pygame.Rect(bx, y, bw, BTN_H), lab, f"brush_{i}"))
        y += BTN_H + 5
        row_btn("Fill soil with brush  [F]", "fill_soil")
        row_btn("Graphs  [G]", "graphs")
        row_btn("Stop & Save  [S]", "stop")
        row_btn("Reset  [R]", "reset")
        row_btn("Quit  [Q]", "quit")
        self.panel_content_bottom = y

    # ---- drawing -----------------------------------------------------
    def _background(self, world: World) -> np.ndarray:
        """Sky gradient + per-cell soil colors, [width, height, 3]; cached."""
        if self._bg is None or self._bg_version != world.soil_version:
            h, g = self.grid_height, world.ground_y
            img = np.zeros((h, self.grid_width, 3), dtype=np.float32)
            t = np.linspace(0, 1, max(g, 1))[:, None, None]
            img[:g] = SKY_TOP * (1 - t) + SKY_BOTTOM * t
            pal = np.array([s[3] for s in SOILS], dtype=np.float32)
            depth = np.linspace(1.0, 0.6, max(h - g, 1))[:, None, None]
            img[g:] = pal[world.soil[g:]] * depth
            self._bg = img.transpose(1, 0, 2).astype(np.uint8)
            self._bg_version = world.soil_version
        return self._bg

    def build_world_rgb(self, world: World, colors: Dict[int, tuple],
                        seeds: Sequence[tuple] = ()) -> np.ndarray:
        """RGB image [width, height, 3] of the world (no display needed)."""
        rgb = self._background(world).copy()
        k = world.kind.T
        rgb[k == WOOD] = WOOD_RGB
        rgb[k == ROOT] = ROOT_RGB
        leaf = (k == LEAF) | (k == NEEDLE)
        if leaf.any() and colors:
            ids = np.fromiter(colors.keys(), dtype=np.int64)
            order = np.argsort(ids)
            ids = ids[order]
            pal = np.array(list(colors.values()), dtype=np.uint8)[order]
            idx = np.searchsorted(ids, world.owner.T[leaf]).clip(0, len(ids) - 1)
            rgb[leaf] = pal[idx]
        for x, y in seeds:
            if 0 <= x < self.grid_width and 0 <= y < self.grid_height:
                rgb[x, y] = SEED_RGB
        return rgb

    def render(self, world: World, colors: Dict[int, tuple], seeds: Sequence[tuple],
               stats: dict, state: dict) -> None:
        """Draw one frame. `state` holds UI values (see TreeEvolutionApp.frame)."""
        self.screen.fill((25, 25, 30))
        if state.get("show_graphs"):
            self._draw_graphs(state.get("history", {}))
        else:
            pygame.surfarray.blit_array(self._small, self.build_world_rgb(world, colors, seeds))
            pygame.transform.scale(self._small, self.grid_rect.size,
                                   self.screen.subsurface(self.grid_rect))
        pygame.draw.rect(self.screen, (90, 90, 110), self.grid_rect, 1)
        self._draw_panel(stats, state)
        pygame.display.flip()
        self.clock.tick(self.target_fps)
        self.fps_actual = self.clock.get_fps()

    def _text(self, text: str, pos, color=(220, 220, 220), font=None) -> None:
        self.screen.blit((font or self.font).render(text, True, color), pos)

    def _draw_panel(self, stats: dict, state: dict) -> None:
        p = self.panel_rect
        pygame.draw.rect(self.screen, (35, 35, 45), p)
        pygame.draw.rect(self.screen, (90, 90, 110), p, 1)
        x, y = p.x + 10, p.y + 8
        if state.get("stopped"):
            status, col = "STOPPED", (255, 200, 80)
        elif state.get("paused"):
            status, col = "PAUSED", (255, 110, 110)
        else:
            status, col = "RUNNING", (120, 220, 120)
        self._text(f"{status}   step {state.get('step', 0)}", (x, y), col, self.font_big)
        lines = [
            f"Population: {stats.get('population', 0)}   seeds: {stats.get('seeds', 0)}",
            f"Species: {stats.get('species', 0)}",
            f"Avg height: {stats.get('avg_height', 0):.1f}  max {stats.get('max_height', 0):.0f}",
            f"Height gene: {stats.get('gene_height', 0):.1f}",
            f"Roots: {stats.get('root_cells', 0):.0f} cells, depth "
            f"{stats.get('root_depth', 0):.1f}/{stats.get('gene_root_depth', 0):.0f}",
            f"Needles: {stats.get('needle_share', 0) * 100:.0f}%",
            f"Branchy: {stats.get('branchy_share', 0) * 100:.0f}%",
            f"Health: {stats.get('avg_health', 0) * 100:.0f}%",
            f"Avg age: {stats.get('avg_age', 0):.0f}",
            f"FPS: {self.fps_actual:.0f}",
        ]
        for i, line in enumerate(lines):
            self._text(line, (x, y + (i + 1) * LINE_H + 6))

        labels = {
            "speed": f"Speed: x{state.get('speed', 1):g}",
            "mut_birth": f"Mut. birth: {state.get('mut_birth', 0) * 100:.0f}%",
            "mut_growth": f"Mut. growth: {state.get('mut_growth', 0) * 100:.1f}%",
            "rain": f"Rain: {state.get('rain', 1) * 100:.0f}%",
            "brush": "Soil brush:",
        }
        for name, ry in self.control_rows_y.items():
            self._text(labels[name], (x, ry + 6))

        mouse = pygame.mouse.get_pos()
        selected = f"brush_{state.get('brush', MIXED)}"
        for b in self.buttons:
            fill = (80, 80, 105) if b.rect.collidepoint(mouse) else (60, 60, 80)
            if b.action == selected:
                fill = (120, 100, 40)
            pygame.draw.rect(self.screen, fill, b.rect)
            pygame.draw.rect(self.screen, (130, 130, 160), b.rect, 1)
            surf = self.font.render(b.label, True, (235, 235, 235))
            self.screen.blit(surf, surf.get_rect(center=b.rect.center))

        hints = state.get("message") or "L-loam S-sand C-clay R-rock M-mix|Mouse on soil = paint"
        for i, line in enumerate(hints.split("|")):
            surf = self.font.render(line, True, (255, 220, 120))
            self.screen.blit(surf, (x, self.panel_content_bottom + 2 + i * LINE_H),
                             area=pygame.Rect(0, 0, p.w - 20, LINE_H))

    def _draw_graphs(self, history: Dict[str, Sequence[float]]) -> None:
        r = self.grid_rect
        pygame.draw.rect(self.screen, (15, 15, 20), r)
        hw, hh = r.w // 2, r.h // 3
        for i, (key, title, color, scale) in enumerate(CHARTS):
            area = pygame.Rect(r.x + (i % 2) * hw, r.y + (i // 2) * hh, hw, hh)
            data = [v * scale for v in history.get(key, []) if v is not None]
            self._chart(area, data, title, color)

    def _chart(self, area: pygame.Rect, data: Sequence[float], title: str, color) -> None:
        inner = pygame.Rect(area.x + 34, area.y + 26, area.w - 44, area.h - 36)
        pygame.draw.rect(self.screen, (70, 70, 85), inner, 1)
        self._text(title, (area.x + 8, area.y + 6), color, self.font_big)
        if len(data) < 2:
            self._text("no data yet", (inner.x + 8, inner.y + 8), (150, 150, 150))
            return
        values = np.asarray(data, dtype=np.float32)
        if len(values) > inner.w:
            values = values[np.linspace(0, len(values) - 1, inner.w).astype(int)]
        vmax = max(1.0, float(values.max()))
        xs = inner.x + np.linspace(0, inner.w - 1, len(values))
        ys = inner.bottom - 1 - values / vmax * (inner.h - 2)
        pygame.draw.lines(self.screen, color, False, list(zip(xs.tolist(), ys.tolist())), 2)
        self._text(f"{vmax:.0f}", (area.x + 4, inner.y), (180, 180, 180))
        self._text("0", (area.x + 4, inner.bottom - 14), (180, 180, 180))
        self._text(f"{data[-1]:.1f}", (inner.right - 44, inner.y + 4), (200, 200, 200))

    # ---- input -------------------------------------------------------
    KEYMAP = {
        pygame.K_SPACE: "pause", pygame.K_s: "stop", pygame.K_g: "graphs",
        pygame.K_r: "reset", pygame.K_q: "quit", pygame.K_ESCAPE: "quit",
        pygame.K_f: "fill_soil",
        pygame.K_EQUALS: "speed_up", pygame.K_PLUS: "speed_up", pygame.K_KP_PLUS: "speed_up",
        pygame.K_MINUS: "speed_down", pygame.K_KP_MINUS: "speed_down",
    }

    def cell_at(self, pos) -> Optional[tuple]:
        """Grid cell under a screen position, or None."""
        if not self.grid_rect.collidepoint(pos):
            return None
        return ((pos[0] - self.grid_rect.x) // self.cell_size,
                (pos[1] - self.grid_rect.y) // self.cell_size)

    def handle_events(self) -> List[str]:
        """Return action strings from keyboard, mouse and window."""
        actions = []
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                actions.append("quit")
            elif event.type == pygame.KEYDOWN:
                if event.key in self.KEYMAP:
                    actions.append(self.KEYMAP[event.key])
                elif pygame.K_1 <= event.key <= pygame.K_8:
                    actions.append(f"speed_set_{event.key - pygame.K_1}")
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                actions.extend(self.actions_at(event.pos))
            elif event.type == pygame.MOUSEMOTION and event.buttons[0]:
                actions.extend(a for a in self.actions_at(event.pos)
                               if a.startswith("paint_"))
        return actions

    def actions_at(self, pos) -> List[str]:
        cell = self.cell_at(pos)
        if cell is not None:
            return [f"paint_{cell[0]}_{cell[1]}"]
        return [b.action for b in self.buttons if b.rect.collidepoint(pos)]

    def close(self) -> None:
        pygame.quit()
