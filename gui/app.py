import customtkinter as ctk
from gui.pages.confidentiality import ConfidentialityPage
from gui.pages.integrity import IntegrityPage
from gui.pages.signature_page import SignaturePage
from gui.pages.certificate_page import CertificatePage

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# ── Light Mode Palette ────────────────────────────────────────────────────────
BG_BASE  = "#f0f4f8"   # window background
BG_SIDE  = "#ffffff"   # sidebar background
PRIMARY  = "#0d7740"   # dark green accent
DIM_TXT  = "#6b7280"   # muted text
NAV_ACT  = "#dcfce7"   # active nav bg
NAV_HOV  = "#f0fdf4"   # hover nav bg
DIVIDER  = "#e2e8f0"   # dividers / rules


def _f(size=12, bold=False):
    return ctk.CTkFont(family="Consolas", size=size, weight="bold" if bold else "normal")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Crypto App Pro  //  Security Suite v1.0.0")
        self.geometry("1220x740")
        self.minsize(1020, 660)
        self.configure(fg_color=BG_BASE)

        self._pages: dict[str, ctk.CTkFrame] = {}
        self._nav_buttons: dict[str, ctk.CTkButton] = {}

        self._setup_grid()
        self._build_sidebar()
        self._build_content()
        self._navigate("confidentiality")

    # ── Grid ──────────────────────────────────────────────────────────────────

    def _setup_grid(self) -> None:
        self.grid_columnconfigure(0, minsize=252, weight=0)
        self.grid_columnconfigure(1, minsize=1,   weight=0)   # divider
        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(0, weight=1)

    # ── Sidebar ───────────────────────────────────────────────────────────────

    def _build_sidebar(self) -> None:
        sb = ctk.CTkFrame(self, corner_radius=0, fg_color=BG_SIDE)
        sb.grid(row=0, column=0, sticky="nsew")
        sb.grid_propagate(False)
        sb.grid_columnconfigure(0, weight=1)
        sb.grid_rowconfigure(9, weight=1)

        # App title
        ctk.CTkLabel(
            sb, text="Crypto App Pro",
            font=_f(16, bold=True), text_color=PRIMARY,
        ).grid(row=0, column=0, padx=18, pady=(26, 2), sticky="w")

        ctk.CTkLabel(
            sb, text="Security Suite  //  v1.0.0",
            font=_f(9), text_color=DIM_TXT,
        ).grid(row=1, column=0, padx=18, pady=(0, 14), sticky="w")

        # Status badge
        badge = ctk.CTkFrame(
            sb, fg_color="#f0fdf4",
            border_color=PRIMARY, border_width=1, corner_radius=4,
        )
        badge.grid(row=2, column=0, padx=12, pady=(0, 14), sticky="ew")
        ctk.CTkLabel(
            badge, text="[●]  SYSTEM STATUS: SECURE",
            font=_f(10, bold=True), text_color=PRIMARY,
        ).grid(padx=10, pady=7)

        # Divider
        ctk.CTkFrame(sb, height=1, corner_radius=0, fg_color=DIVIDER).grid(
            row=3, column=0, padx=12, pady=(0, 10), sticky="ew"
        )
        ctk.CTkLabel(sb, text="MODULES", font=_f(9), text_color=DIM_TXT).grid(
            row=4, column=0, padx=18, pady=(0, 4), sticky="w"
        )

        # Nav buttons
        nav_items = [
            ("confidentiality", ">  Confidentiality"),
            ("integrity",       ">  Integrity"),
            ("signature",       ">  Digital Signatures"),
            ("certificate",     ">  Certificates"),
        ]
        for idx, (key, label) in enumerate(nav_items):
            btn = ctk.CTkButton(
                sb,
                text=label,
                font=_f(11, bold=True),
                height=42, corner_radius=4, anchor="w",
                fg_color="transparent", text_color=DIM_TXT,
                hover_color=NAV_HOV, border_width=0,
                command=lambda k=key: self._navigate(k),
            )
            btn.grid(row=idx + 5, column=0, padx=10, pady=2, sticky="ew")
            self._nav_buttons[key] = btn

        # Footer
        ctk.CTkFrame(sb, height=1, corner_radius=0, fg_color=DIVIDER).grid(
            row=10, column=0, padx=12, pady=(0, 8), sticky="ew"
        )
        ctk.CTkLabel(
            sb, text="CONN: ENCRYPTED  //  AES-256-GCM",
            font=_f(8), text_color="#cbd5e1",
        ).grid(row=11, column=0, padx=18, pady=(0, 14), sticky="w")

        # Sidebar right border
        ctk.CTkFrame(self, width=1, corner_radius=0, fg_color=DIVIDER).grid(
            row=0, column=1, sticky="ns"
        )

    # ── Content area ──────────────────────────────────────────────────────────

    def _build_content(self) -> None:
        content = ctk.CTkFrame(self, corner_radius=0, fg_color=BG_BASE)
        content.grid(row=0, column=2, sticky="nsew")
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=1)

        page_classes = {
            "confidentiality": ConfidentialityPage,
            "integrity":       IntegrityPage,
            "signature":       SignaturePage,
            "certificate":     CertificatePage,
        }
        for name, cls in page_classes.items():
            page = cls(content)
            page.grid(row=0, column=0, sticky="nsew")
            self._pages[name] = page

    # ── Navigation ────────────────────────────────────────────────────────────

    def _navigate(self, page_key: str) -> None:
        for key, btn in self._nav_buttons.items():
            if key == page_key:
                btn.configure(
                    fg_color=NAV_ACT, text_color=PRIMARY,
                    border_color=PRIMARY, border_width=1,
                )
            else:
                btn.configure(
                    fg_color="transparent", text_color=DIM_TXT, border_width=0,
                )
        self._pages[page_key].tkraise()
