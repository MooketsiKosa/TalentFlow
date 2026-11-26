from __future__ import annotations

import flet as ft

from talentflow.api_client import ApiError
from talentflow.service import TalentService
from talentflow.ui.candidates import CandidatesView
from talentflow.ui.dashboard import DashboardView
from talentflow.ui.jobs import JobsView
from talentflow.ui.widgets import ACCENT, BG, BORDER, DANGER, MUTED, SURFACE, card


class TalentFlowApp:
    """Main shell: side navigation plus the active view."""

    def __init__(self, page: ft.Page, service: TalentService):
        self.page = page
        self.service = service
        self.views = [
            DashboardView(page, service),
            CandidatesView(page, service),
            JobsView(page, service),
        ]
        self.content = ft.Container(expand=True, padding=28, bgcolor=BG)
        self.rail = ft.NavigationRail(
            selected_index=0,
            label_type=ft.NavigationRailLabelType.ALL,
            min_width=96,
            bgcolor=SURFACE,
            indicator_color="#337c8cff",
            leading=ft.Container(
                content=ft.Column(
                    [
                        ft.Icon(ft.Icons.HUB_OUTLINED, color=ACCENT, size=30),
                        ft.Text("TalentFlow", size=12, weight=ft.FontWeight.BOLD),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=4,
                ),
                padding=ft.Padding.only(top=18, bottom=14),
            ),
            destinations=[
                ft.NavigationRailDestination(
                    icon=ft.Icons.DASHBOARD_OUTLINED,
                    selected_icon=ft.Icons.DASHBOARD,
                    label="Dashboard",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.GROUPS_OUTLINED, selected_icon=ft.Icons.GROUPS, label="Candidates"
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.WORK_OUTLINE, selected_icon=ft.Icons.WORK, label="Jobs"
                ),
            ],
            trailing=ft.IconButton(
                icon=ft.Icons.REFRESH, tooltip="Reload from MockAPI", on_click=self._on_reload
            ),
            on_change=self._on_nav,
        )

    async def start(self) -> None:
        self.page.add(
            ft.Row(
                [self.rail, ft.VerticalDivider(width=1, color=BORDER), self.content],
                expand=True,
                spacing=0,
            )
        )
        await self.load()

    async def load(self, force: bool = False) -> None:
        """Load data with a spinner, then show the selected view (or an error card)."""
        self._show_loading()
        try:
            await self.service.load(force=force)
        except ApiError as err:
            self._show_error(str(err))
            return
        await self._show_view(self.rail.selected_index)

    async def _show_view(self, index: int) -> None:
        view = self.views[index]
        self.content.content = view.root
        self.content.update()
        await view.refresh()

    def _show_loading(self) -> None:
        self.content.content = ft.Column(
            [ft.ProgressRing(color=ACCENT), ft.Text("Loading from MockAPI…", color=MUTED)],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=14,
        )
        self.content.update()

    def _show_error(self, message: str) -> None:
        self.content.content = ft.Container(
            alignment=ft.Alignment.CENTER,
            content=card(
                ft.Column(
                    [
                        ft.Icon(ft.Icons.ERROR_OUTLINE, color=DANGER, size=40),
                        ft.Text("Couldn’t load your data", size=18, weight=ft.FontWeight.W_600),
                        ft.Text(message, color=MUTED, text_align=ft.TextAlign.CENTER),
                        ft.Text(
                            "Check API_BASE_URL in config.py and that the “candidates” and "
                            "“jobs” resources exist.",
                            size=12,
                            color=MUTED,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        ft.Button("Try again", icon=ft.Icons.REFRESH, on_click=self._on_reload),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=12,
                    tight=True,
                ),
                padding=32,
                width=460,
            ),
        )
        self.content.update()

    async def _on_nav(self, e) -> None:
        if not self.service.loaded:
            await self.load()
            return
        await self._show_view(e.control.selected_index)

    async def _on_reload(self, e) -> None:
        await self.load(force=True)
