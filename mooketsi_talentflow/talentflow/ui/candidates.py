from __future__ import annotations

import flet as ft

from talentflow.models import STAGES, Candidate
from talentflow.service import TalentService
from talentflow.ui.widgets import (
    DANGER,
    MUTED,
    SURFACE,
    avatar,
    card,
    confirm,
    dropdown,
    empty_state,
    guarded,
    notify,
    page_header,
    rating_stars,
    skill_chip,
    stage_chip,
    text_field,
)


class CandidatesView:
    """Search, filter, add/edit/delete and advance candidates."""

    def __init__(self, page: ft.Page, service: TalentService):
        self.page = page
        self.service = service
        self.query = ""
        self.stage_filter = "All"

        self.search = text_field(
            "Search name, role, skill or location",
            prefix_icon=ft.Icons.SEARCH,
            expand=True,
            on_change=self._on_search,
        )
        self.stage_dropdown = dropdown(
            "Stage", ["All", *STAGES], "All", width=180, on_select=self._on_stage
        )
        self.count_text = ft.Text("", size=13, color=MUTED)
        self.list_view = ft.ListView(expand=True, spacing=12)

        add_button = ft.Button(
            "Add candidate", icon=ft.Icons.PERSON_ADD_ALT_1_OUTLINED, on_click=self._on_add
        )
        self.root = ft.Column(
            [
                page_header("Candidates", "Search, filter and move people through the pipeline", add_button),
                ft.Row([self.search, self.stage_dropdown]),
                self.count_text,
                self.list_view,
            ],
            expand=True,
            spacing=16,
        )

    async def refresh(self) -> None:
        results = self.service.search_candidates(self.query, self.stage_filter)
        total = len(self.service.candidates)
        self.count_text.value = f"Showing {len(results)} of {total} candidates"
        if results:
            self.list_view.controls = [self._candidate_card(c) for c in results]
        else:
            self.list_view.controls = [
                empty_state(ft.Icons.SEARCH_OFF, "No candidates match your filters")
            ]
        self.root.update()

    def _candidate_card(self, c: Candidate) -> ft.Container:
        next_stage = c.next_stage
        details = ft.Column(
            [
                ft.Text(c.name, size=16, weight=ft.FontWeight.W_600),
                ft.Text(
                    " · ".join(p for p in (c.role, c.location) if p) or "No role set",
                    size=13,
                    color=MUTED,
                ),
                ft.Row(
                    [
                        ft.Icon(ft.Icons.EMAIL_OUTLINED, size=14, color=MUTED),
                        ft.Text(c.email or "No email", size=12, color=MUTED),
                    ],
                    spacing=6,
                ),
                ft.Row([skill_chip(s) for s in c.skills], wrap=True, spacing=6, run_spacing=6),
            ],
            spacing=4,
            expand=True,
        )
        actions = ft.Row(
            [
                ft.IconButton(
                    icon=ft.Icons.ARROW_CIRCLE_RIGHT_OUTLINED,
                    tooltip=f"Advance to {next_stage}" if next_stage else "Final stage",
                    disabled=next_stage is None,
                    data=c.id,
                    on_click=self._on_advance,
                ),
                ft.IconButton(
                    icon=ft.Icons.EDIT_OUTLINED, tooltip="Edit", data=c.id, on_click=self._on_edit
                ),
                ft.IconButton(
                    icon=ft.Icons.DELETE_OUTLINE,
                    tooltip="Delete",
                    icon_color=DANGER,
                    data=c.id,
                    on_click=self._on_delete,
                ),
            ],
            spacing=0,
        )
        return card(
            ft.Row(
                [
                    avatar(c.name),
                    details,
                    ft.Column(
                        [stage_chip(c.stage), rating_stars(c.rating)],
                        horizontal_alignment=ft.CrossAxisAlignment.END,
                        spacing=8,
                    ),
                    actions,
                ],
                spacing=16,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=16,
            tooltip=c.notes or None,
        )

    async def _on_search(self, e) -> None:
        self.query = e.control.value or ""
        await self.refresh()

    async def _on_stage(self, e) -> None:
        self.stage_filter = e.control.value or "All"
        await self.refresh()

    async def _on_add(self, e) -> None:
        await self._open_form(None)

    async def _on_edit(self, e) -> None:
        candidate = self._find(e.control.data)
        if candidate:
            await self._open_form(candidate)

    async def _on_advance(self, e) -> None:
        candidate = self._find(e.control.data)
        if not candidate:
            return
        if await guarded(self.page, self.service.advance_candidate(candidate.id)):
            notify(self.page, f"{candidate.name} moved to {candidate.next_stage}")
            await self.refresh()

    async def _on_delete(self, e) -> None:
        candidate = self._find(e.control.data)
        if not candidate:
            return

        async def do_delete():
            if await guarded(self.page, self.service.delete_candidate(candidate.id)):
                notify(self.page, f"Deleted {candidate.name}")
                await self.refresh()

        confirm(self.page, "Delete candidate?", f"Remove {candidate.name} permanently?", do_delete)

    def _find(self, candidate_id: str) -> Candidate | None:
        return next((c for c in self.service.candidates if c.id == candidate_id), None)

    async def _open_form(self, existing: Candidate | None) -> None:
        """Add/edit dialog; pass an existing candidate to edit it."""
        base = existing or Candidate(name="")
        name = text_field("Full name", base.name, autofocus=True)
        email = text_field("Email", base.email, keyboard_type=ft.KeyboardType.EMAIL)
        role = text_field("Role applied for", base.role, helper="Match a job title to count as an applicant")
        location = text_field("Location", base.location)
        skills = text_field("Skills (comma separated)", ", ".join(base.skills))
        stage = dropdown("Stage", STAGES, base.stage)
        rating = dropdown("Rating (0-5)", [str(i) for i in range(6)], str(base.rating))
        notes = text_field("Notes", base.notes, multiline=True, min_lines=2, max_lines=4)
        save_button = ft.Button("Save")

        def close(e) -> None:
            self.page.pop_dialog()

        async def save(e) -> None:
            # Validate before calling the API
            name.error = None
            email.error = None
            if not (name.value or "").strip():
                name.error = "Name is required"
            if email.value and "@" not in email.value:
                email.error = "Enter a valid email"
            if name.error or email.error:
                name.update()
                email.update()
                return
            candidate = Candidate(
                id=base.id,
                name=name.value.strip(),
                email=(email.value or "").strip(),
                role=(role.value or "").strip(),
                location=(location.value or "").strip(),
                skills=[s.strip() for s in (skills.value or "").split(",") if s.strip()],
                stage=stage.value or "Applied",
                rating=int(rating.value or 0),
                notes=(notes.value or "").strip(),
            )
            save_button.disabled = True
            save_button.update()
            call = (
                self.service.update_candidate(candidate)
                if existing
                else self.service.add_candidate(candidate)
            )
            if await guarded(self.page, call):
                self.page.pop_dialog()
                notify(self.page, "Candidate saved")
                await self.refresh()
            else:
                save_button.disabled = False
                save_button.update()

        save_button.on_click = save
        self.page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Edit candidate" if existing else "Add candidate"),
                content=ft.Container(
                    width=480,
                    content=ft.Column(
                        [name, email, role, location, skills, ft.Row([stage, rating]), notes],
                        tight=True,
                        spacing=14,
                        scroll=ft.ScrollMode.AUTO,
                    ),
                ),
                actions=[ft.TextButton("Cancel", on_click=close), save_button],
                actions_alignment=ft.MainAxisAlignment.END,
            )
        )
