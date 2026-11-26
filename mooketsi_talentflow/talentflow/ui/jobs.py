from __future__ import annotations

import flet as ft

from talentflow.models import Job
from talentflow.service import TalentService
from talentflow.ui.widgets import (
    DANGER,
    MUTED,
    SUCCESS,
    card,
    confirm,
    dropdown,
    empty_state,
    guarded,
    notify,
    page_header,
    status_chip,
    text_field,
)


class JobsView:
    """Job cards with an open/closed switch and applicant counts."""

    def __init__(self, page: ft.Page, service: TalentService):
        self.page = page
        self.service = service
        self.status_filter = "All"

        self.status_dropdown = dropdown(
            "Status", ["All", "Open", "Closed"], "All", width=180, on_select=self._on_filter
        )
        self.grid = ft.ResponsiveRow(spacing=16, run_spacing=16)
        add_button = ft.Button("Add job", icon=ft.Icons.ADD_BUSINESS_OUTLINED, on_click=self._on_add)
        self.root = ft.Column(
            [
                page_header("Jobs", "Manage openings and see who has applied", add_button),
                self.status_dropdown,
                self.grid,
            ],
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=16,
        )

    async def refresh(self) -> None:
        jobs = self.service.filter_jobs(self.status_filter)
        if jobs:
            self.grid.controls = [self._job_card(j) for j in jobs]
        else:
            self.grid.controls = [
                ft.Container(
                    empty_state(ft.Icons.WORK_OUTLINE, "No jobs to show"), col={"xs": 12}
                )
            ]
        self.root.update()

    def _job_card(self, job: Job) -> ft.Container:
        applicants = self.service.applicant_count(job)
        body = ft.Column(
            [
                ft.Row(
                    [
                        ft.Text(job.title, size=17, weight=ft.FontWeight.W_600, expand=True),
                        status_chip(job.is_open),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Text(
                    " · ".join(p for p in (job.department, job.location) if p) or "No details",
                    size=13,
                    color=MUTED,
                ),
                ft.Row(
                    [
                        self._metric("Openings", job.openings),
                        self._metric("Applicants", applicants),
                    ],
                    spacing=32,
                ),
                ft.Divider(height=1, color="#2a3050"),
                ft.Row(
                    [
                        ft.Switch(
                            label="Accepting applications",
                            value=job.is_open,
                            active_color=SUCCESS,
                            data=job.id,
                            on_change=self._on_toggle,
                        ),
                        ft.Row(
                            [
                                ft.IconButton(
                                    icon=ft.Icons.EDIT_OUTLINED,
                                    tooltip="Edit",
                                    data=job.id,
                                    on_click=self._on_edit,
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    tooltip="Delete",
                                    icon_color=DANGER,
                                    data=job.id,
                                    on_click=self._on_delete,
                                ),
                            ],
                            spacing=0,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
            ],
            spacing=10,
        )
        return card(body, col={"xs": 12, "md": 6, "xl": 4})

    @staticmethod
    def _metric(label: str, value: int) -> ft.Column:
        return ft.Column(
            [
                ft.Text(str(value), size=22, weight=ft.FontWeight.BOLD),
                ft.Text(label, size=12, color=MUTED),
            ],
            spacing=0,
        )

    async def _on_filter(self, e) -> None:
        self.status_filter = e.control.value or "All"
        await self.refresh()

    async def _on_add(self, e) -> None:
        await self._open_form(None)

    async def _on_edit(self, e) -> None:
        job = self._find(e.control.data)
        if job:
            await self._open_form(job)

    async def _on_toggle(self, e) -> None:
        job_id, is_open = e.control.data, bool(e.control.value)
        if await guarded(self.page, self.service.set_job_open(job_id, is_open)):
            notify(self.page, "Job opened" if is_open else "Job closed")
        await self.refresh()

    async def _on_delete(self, e) -> None:
        job = self._find(e.control.data)
        if not job:
            return

        async def do_delete():
            if await guarded(self.page, self.service.delete_job(job.id)):
                notify(self.page, f"Deleted {job.title}")
                await self.refresh()

        confirm(self.page, "Delete job?", f"Remove “{job.title}” permanently?", do_delete)

    def _find(self, job_id: str) -> Job | None:
        return next((j for j in self.service.jobs if j.id == job_id), None)

    async def _open_form(self, existing: Job | None) -> None:
        """Add/edit dialog; pass an existing job to edit it."""
        base = existing or Job(title="")
        title = text_field("Job title", base.title, autofocus=True)
        department = text_field("Department", base.department)
        location = text_field("Location", base.location)
        openings = text_field(
            "Openings",
            str(base.openings),
            keyboard_type=ft.KeyboardType.NUMBER,
            input_filter=ft.NumbersOnlyInputFilter(),
        )
        is_open = ft.Switch(label="Accepting applications", value=base.is_open, active_color=SUCCESS)
        save_button = ft.Button("Save")

        def close(e) -> None:
            self.page.pop_dialog()

        async def save(e) -> None:
            # Validate before calling the API
            title.error = None
            openings.error = None
            if not (title.value or "").strip():
                title.error = "Title is required"
            if not (openings.value or "").isdigit() or int(openings.value) < 1:
                openings.error = "Enter 1 or more"
            if title.error or openings.error:
                title.update()
                openings.update()
                return
            job = Job(
                id=base.id,
                title=title.value.strip(),
                department=(department.value or "").strip(),
                location=(location.value or "").strip(),
                openings=int(openings.value),
                status="open" if is_open.value else "closed",
            )
            save_button.disabled = True
            save_button.update()
            call = self.service.update_job(job) if existing else self.service.add_job(job)
            if await guarded(self.page, call):
                self.page.pop_dialog()
                notify(self.page, "Job saved")
                await self.refresh()
            else:
                save_button.disabled = False
                save_button.update()

        save_button.on_click = save
        self.page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Edit job" if existing else "Add job"),
                content=ft.Container(
                    width=440,
                    content=ft.Column(
                        [title, department, location, openings, is_open],
                        tight=True,
                        spacing=14,
                    ),
                ),
                actions=[ft.TextButton("Cancel", on_click=close), save_button],
                actions_alignment=ft.MainAxisAlignment.END,
            )
        )
