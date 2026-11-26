import flet as ft

import config
from talentflow.api_client import ApiClient
from talentflow.service import TalentService
from talentflow.ui.app import TalentFlowApp
from talentflow.ui.widgets import ACCENT, BG


async def main(page: ft.Page) -> None:
    page.title = "TalentFlow"
    page.theme_mode = ft.ThemeMode.DARK
    page.theme = ft.Theme(color_scheme_seed=ACCENT)
    page.bgcolor = BG
    page.padding = 0
    page.window.width = 1280
    page.window.height = 800
    page.window.min_width = 900
    page.window.min_height = 600

    client = ApiClient(config.API_BASE_URL, config.REQUEST_TIMEOUT)
    app = TalentFlowApp(page, TalentService(client))
    await app.start()


if __name__ == "__main__":
    ft.run(main)
