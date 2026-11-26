from __future__ import annotations

import flet as ft

from talentflow.api_client import ApiError

# Dark theme palette
BG = "#0e1120"
SURFACE = "#161a2e"
SURFACE_ALT = "#1f2440"
BORDER = "#2a3050"
MUTED = "#8b93b5"
ACCENT = "#7c8cff"
AMBER = "#fbbf24"
DANGER = "#f87171"
SUCCESS = "#34d399"

STAGE_COLORS = {
    "Applied": "#64748b",
    "Screening": "#38bdf8",
    "Interview": "#a78bfa",
    "Offer": "#fbbf24",
    "Hired": "#34d399",
    "Rejected": "#f87171",
}


def tint(color: str, opacity: float = 0.15) -> str:
    """Convert '#rrggbb' to Flet's '#aarrggbb' format with the given opacity."""
    alpha = round(max(0.0, min(1.0, opacity)) * 255)
    return f"#{alpha:02x}{color.lstrip('#')}"


def card(content: ft.Control, padding: float = 20, **kwargs) -> ft.Container:
    return ft.Container(
        content=content,
        padding=padding,
        bgcolor=SURFACE,
        border=ft.Border.all(1, BORDER),
        border_radius=16,
        **kwargs,
    )


def page_header(title: str, subtitle: str, action: ft.Control | None = None) -> ft.Row:
    return ft.Row(
        [
            ft.Column(
                [
                    ft.Text(title, size=28, weight=ft.FontWeight.BOLD),
                    ft.Text(subtitle, size=14, color=MUTED),
                ],
                spacing=2,
            ),
            action or ft.Container(),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )


def stat_card(icon: str, label: str, value: int, color: str, **kwargs) -> ft.Container:
    badge = ft.Container(
        content=ft.Icon(icon, color=color, size=26),
        width=52,
        height=52,
        border_radius=14,
        bgcolor=tint(color),
        alignment=ft.Alignment.CENTER,
    )
    return card(
        ft.Row(
            [
                badge,
                ft.Column(
                    [
                        ft.Text(str(value), size=30, weight=ft.FontWeight.BOLD),
                        ft.Text(label, size=13, color=MUTED),
                    ],
                    spacing=0,
                ),
            ],
            spacing=16,
        ),
        **kwargs,
    )


def stage_chip(stage: str) -> ft.Container:
    color = STAGE_COLORS.get(stage, MUTED)
    return ft.Container(
        content=ft.Text(stage, size=11, weight=ft.FontWeight.W_600, color=color),
        padding=ft.Padding.symmetric(horizontal=10, vertical=4),
        border_radius=20,
        bgcolor=tint(color),
    )


def status_chip(is_open: bool) -> ft.Container:
    color = SUCCESS if is_open else MUTED
    return ft.Container(
        content=ft.Text(
            "Open" if is_open else "Closed", size=11, weight=ft.FontWeight.W_600, color=color
        ),
        padding=ft.Padding.symmetric(horizontal=10, vertical=4),
        border_radius=20,
        bgcolor=tint(color),
    )


def skill_chip(skill: str) -> ft.Container:
    return ft.Container(
        content=ft.Text(skill, size=11, color=MUTED),
        padding=ft.Padding.symmetric(horizontal=8, vertical=3),
        border_radius=8,
        border=ft.Border.all(1, BORDER),
    )


def rating_stars(rating: int) -> ft.Row:
    return ft.Row(
        [
            ft.Icon(
                ft.Icons.STAR if i < rating else ft.Icons.STAR_BORDER,
                size=16,
                color=AMBER if i < rating else BORDER,
            )
            for i in range(5)
        ],
        spacing=0,
        tight=True,
    )


def avatar(name: str, size: int = 44) -> ft.Container:
    parts = name.split()
    initials = "".join(p[0] for p in parts[:2]).upper() or "?"
    return ft.Container(
        content=ft.Text(initials, weight=ft.FontWeight.BOLD, color=ACCENT, size=size * 0.34),
        width=size,
        height=size,
        border_radius=size / 2,
        bgcolor=tint(ACCENT, 0.18),
        alignment=ft.Alignment.CENTER,
    )


def empty_state(icon: str, message: str) -> ft.Container:
    return ft.Container(
        content=ft.Column(
            [
                ft.Icon(icon, size=48, color=BORDER),
                ft.Text(message, color=MUTED),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
        ),
        alignment=ft.Alignment.CENTER,
        padding=40,
    )


def text_field(label: str, value: str = "", **kwargs) -> ft.TextField:
    return ft.TextField(
        label=label,
        value=value,
        border_radius=10,
        border_color=BORDER,
        focused_border_color=ACCENT,
        **kwargs,
    )


def dropdown(label: str, options: list[str], value: str, **kwargs) -> ft.Dropdown:
    return ft.Dropdown(
        label=label,
        value=value,
        options=[ft.DropdownOption(key=o, text=o) for o in options],
        border_radius=10,
        border_color=BORDER,
        focused_border_color=ACCENT,
        **kwargs,
    )


def notify(page: ft.Page, message: str, error: bool = False) -> None:
    page.show_dialog(
        ft.SnackBar(
            ft.Text(message, color="#ffffff"),
            bgcolor="#7f1d1d" if error else "#14532d",
            duration=3500,
        )
    )


async def guarded(page: ft.Page, awaitable) -> bool:
    """Await an API call; on failure show an error message and return False."""
    try:
        await awaitable
        return True
    except ApiError as err:
        notify(page, str(err), error=True)
    except ValueError as err:
        notify(page, str(err), error=True)
    return False


def confirm(page: ft.Page, title: str, message: str, on_confirm) -> None:
    """Show a delete confirmation dialog and run on_confirm if accepted."""

    async def yes(e):
        page.pop_dialog()
        await on_confirm()

    def no(e):
        page.pop_dialog()

    page.show_dialog(
        ft.AlertDialog(
            modal=True,
            title=ft.Text(title),
            content=ft.Text(message),
            actions=[
                ft.TextButton("Cancel", on_click=no),
                ft.Button("Delete", bgcolor=DANGER, color="#ffffff", on_click=yes),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
    )
