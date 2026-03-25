import customtkinter as ctk
from gui.pages.confidentiality import ConfidentialityPage
from gui.pages.integrity import IntegrityPage
from gui.pages.signature_page import SignaturePage
from gui.pages.certificate_page import CertificatePage

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ── Terminal / Hacker Palette ─────────────────────────────────────────────────
BG_VOID  = "#000000"
BG_DARK  = "#0b0b0b"
NEON_GRN = "#00FF41"
DIM_GRN  = "#005c16"
DEEP_GRN = "#002d0f"
RULE_GRN = "#003310"


def _f(size=12, bold=False):
    return ctk.CTkFont(family="Consolas", size=size, weight="bold" if bold else "normal")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("CRYPTO_APP_PRO  //  TERMINAL v1.0.0")
        self.geometry("1220x740")
        self.minsize(1020, 660)
        self.configure(fg_color=BG_VOID)

        self._pages: dict[str, ctk.CTkFrame] = {}
        self._nav_buttons: dict[str, ctk.CTkButton] = {}

        self._setup_grid()
        self._build_sidebar()
        self._build_content()
        self._navigate("confidentiality")

    # ── Grid ──────────────────────────────────────────────────────────────────

    def _setup_grid(self) -> None:
        # col 0 = sidebar │ col 1 = 2-px neon divider │ col 2 = content
        self.grid_columnconfigure(0, minsize=252, weight=0)
        self.grid_columnconfigure(1, minsize=2,   weight=0)
        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(0, weight=1)

    # ── Sidebar ───────────────────────────────────────────────────────────────

    def _build_sidebar(self) -> None:
        sb = ctk.CTkFrame(self, corner_radius=0, fg_color=BG_VOID)
        sb.grid(row=0, column=0, sticky="nsew")
        sb.grid_propagate(False)
        sb.grid_columnconfigure(0, weight=1)
        sb.grid_rowconfigure(9, weight=1)   # spacer pushes footer down

        # ── App title ────────────────────────────────────────────────────────
        ctk.CTkLabel(
            sb, text="CRYPTO_APP_PRO",
            font=_f(15, bold=True), text_color=NEON_GRN,
        ).grid(row=0, column=0, padx=16, pady=(26, 2), sticky="w")

        ctk.CTkLabel(
            sb, text="// SECURITY SUITE   v1.0.0",
            font=_f(9), text_color=DIM_GRN,
        ).grid(row=1, column=0, padx=16, pady=(0, 14), sticky="w")

        # ── Status badge ─────────────────────────────────────────────────────
        badge = ctk.CTkFrame(
            sb, fg_color="#001a08",
            border_color=NEON_GRN, border_width=1, corner_radius=2,
        )
        badge.grid(row=2, column=0, padx=12, pady=(0, 14), sticky="ew")
        ctk.CTkLabel(
            badge, text="[●]  SYSTEM STATUS: SECURE",
            font=_f(10, bold=True), text_color=NEON_GRN,
        ).grid(padx=10, pady=7)

        # ── Divider ───────────────────────────────────────────────────────────
        ctk.CTkFrame(sb, height=1, corner_radius=0, fg_color=RULE_GRN).grid(
            row=3, column=0, padx=12, pady=(0, 10), sticky="ew"
        )

        ctk.CTkLabel(sb, text="// MODULES", font=_f(9), text_color=DIM_GRN).grid(
            row=4, column=0, padx=16, pady=(0, 4), sticky="w"
        )

        # ── Nav buttons ───────────────────────────────────────────────────────
        nav_items = [
            ("confidentiality", ">  CONFIDENTIALITY"),
            ("integrity",       ">  INTEGRITY"),
            ("signature",       ">  DIGITAL SIGNATURES"),
            ("certificate",     ">  CERTIFICATES"),
        ]
        for idx, (key, label) in enumerate(nav_items):
            btn = ctk.CTkButton(
                sb,
                text=label,
                font=_f(11, bold=True),
                height=42, corner_radius=2, anchor="w",
                fg_color="transparent", text_color=DIM_GRN,
                hover_color=DEEP_GRN, border_width=0,
                command=lambda k=key: self._navigate(k),
            )
            btn.grid(row=idx + 5, column=0, padx=10, pady=2, sticky="ew")
            self._nav_buttons[key] = btn

        # ── Footer ────────────────────────────────────────────────────────────
        ctk.CTkFrame(sb, height=1, corner_radius=0, fg_color=RULE_GRN).grid(
            row=10, column=0, padx=12, pady=(0, 8), sticky="ew"
        )
        ctk.CTkLabel(
            sb, text="CONN: ENCRYPTED  //  AES-256-GCM",
            font=_f(8), text_color=RULE_GRN,
        ).grid(row=11, column=0, padx=16, pady=(0, 14), sticky="w")

        # ── Neon green vertical divider ───────────────────────────────────────
        ctk.CTkFrame(self, width=2, corner_radius=0, fg_color=NEON_GRN).grid(
            row=0, column=1, sticky="ns"
        )

    # ── Content area ──────────────────────────────────────────────────────────

    def _build_content(self) -> None:
        content = ctk.CTkFrame(self, corner_radius=0, fg_color=BG_DARK)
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
                    fg_color="#001a08", text_color=NEON_GRN,
                    border_color=NEON_GRN, border_width=1,
                )
            else:
                btn.configure(
                    fg_color="transparent", text_color=DIM_GRN, border_width=0,
                )
        self._pages[page_key].tkraise()
