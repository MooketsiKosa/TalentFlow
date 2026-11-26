from __future__ import annotations

import flet as ft

from talentflow.models import STAGES
from talentflow.service import TalentService
from talentflow.ui.widgets import (
    ACCENT,
    AMBER,
    MUTED,
    SUCCESS,
    SURFACE_ALT,
    STAGE_COLORS,
    avatar,
    card,
    empty_state,
    page_header,
    stage_chip,
    stat_card,
)


class DashboardView:
    """Stat cards, pipeline chart, recent candidates and open roles."""

    CHART_HEIGHT = 170

    def __init__(self, page: ft.Page, service: TalentService):
        self.page = page
        self.service = service
        self.root = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=24)

    async def refresh(self) -> None:
        stats = self.service.stats()
        col = {"xs": 12, "sm": 6, "xl": 3}
        self.root.controls = [
            page_header("Dashboard", "Your hiring pipeline at a glance"),
            ft.ResponsiveRow(
                [
                    stat_card(ft.Icons.GROUPS_OUTLINED, "Total candidates", stats.total_candidates, ACCENT, col=col),
                    stat_card(ft.Icons.WORK_OUTLINE, "Open jobs", stats.open_jobs, "#38bdf8", col=col),
                    stat_card(ft.Icons.FORUM_OUTLINED, "Interviews", stats.interviews, "#a78bfa", col=col),
                    stat_card(ft.Icons.CHECK_CIRCLE_OUTLINE, "Hires", stats.hires, SUCCESS, col=col),
                ],
                spacing=16,
                run_spacing=16,
            ),
            ft.ResponsiveRow(
                [
                    ft.Container(self._pipeline_chart(stats.pipeline), col={"xs": 12, "lg": 7}),
                    ft.Column(
                        [self._recent_card(), self._open_roles_card()],
                        col={"xs": 12, "lg": 5},
                        spacing=16,
                    ),
                ],
                spacing=16,
                run_spacing=16,
            ),
        ]
        self.root.update()

    def _pipeline_chart(self, pipeline: dict[str, int]) -> ft.Container:
        """Bar chart built from containers, scaled to the busiest stage."""
        peak = max(pipeline.values()) or 1
        columns = []
        for stage in STAGES:
            count = pipeline[stage]
            height = max(6, int(self.CHART_HEIGHT * count / peak)) if count else 6
            columns.append(
                ft.Container(
                    expand=True,
                    height=self.CHART_HEIGHT + 56,
                    content=ft.Column(
                        [
                            ft.Text(str(count), weight=ft.FontWeight.BOLD),
                            ft.Container(
                                width=44,
                                height=height,
                                bgcolor=STAGE_COLORS[stage] if count else SURFACE_ALT,
                                border_radius=ft.BorderRadius.only(top_left=8, top_right=8),
                            ),
                            ft.Text(stage, size=12, color=MUTED),
                        ],
                        alignment=ft.MainAxisAlignment.END,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=6,
                    ),
                )
            )
        return card(
            ft.Column(
                [
                    ft.Text("Pipeline by stage", size=18, weight=ft.FontWeight.W_600),
                    ft.Row(columns, vertical_alignment=ft.CrossAxisAlignment.END),
                ],
                spacing=20,
            )
        )

    def _recent_card(self) -> ft.Container:
        recent = list(reversed(self.service.candidates[-5:]))
        rows: list[ft.Control] = []
        for c in recent:
            rows.append(
                ft.Row(
                    [
                        avatar(c.name, 36),
                        ft.Column(
                            [
                                ft.Text(c.name, weight=ft.FontWeight.W_600, size=14),
                                ft.Text(c.role or "No role set", size=12, color=MUTED),
                            ],
                            spacing=0,
                            expand=True,
                        ),
                        stage_chip(c.stage),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                )
            )
        if not rows:
            rows = [empty_state(ft.Icons.GROUPS_OUTLINED, "No candidates yet")]
        return card(
            ft.Column(
                [ft.Text("Recently added", size=18, weight=ft.FontWeight.W_600), *rows],
                spacing=14,
            )
        )

    def _open_roles_card(self) -> ft.Container:
        open_jobs = self.service.filter_jobs("Open")
        rows: list[ft.Control] = []
        for job in open_jobs[:5]:
            rows.append(
                ft.Row(
                    [
                        ft.Column(
                            [
                                ft.Text(job.title, weight=ft.FontWeight.W_600, size=14),
                                ft.Text(f"{job.department} · {job.location}", size=12, color=MUTED),
                            ],
                            spacing=0,
                            expand=True,
                        ),
                        ft.Text(
                            f"{self.service.applicant_count(job)} applicants",
                            size=12,
                            color=AMBER,
                        ),
                    ]
                )
            )
        if not rows:
            rows = [empty_state(ft.Icons.WORK_OUTLINE, "No open roles")]
        return card(
            ft.Column(
                [ft.Text("Open positions", size=18, weight=ft.FontWeight.W_600), *rows],
                spacing=14,
            )
        )
