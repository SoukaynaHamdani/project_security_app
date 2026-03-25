import customtkinter as ctk
from core.certificate import CertificateGenerator

# ── Light Mode Palette ────────────────────────────────────────────────────────
BG_CARD  = "#ffffff"
PRIMARY  = "#0d7740"
BLUE     = "#0284c7"
AMBER    = "#d97706"
DIM_TXT  = "#6b7280"
BODY_TXT = "#1e293b"
DIVIDER  = "#e2e8f0"
ERR_RED  = "#dc2626"
INPUT_BG = "#f8fafc"


def _f(size=12, bold=False):
    return ctk.CTkFont(family="Consolas", size=size, weight="bold" if bold else "normal")


def _terminal_box(parent, height, state="normal"):
    return ctk.CTkTextbox(
        parent, height=height,
        font=_f(11), fg_color=INPUT_BG,
        text_color=BODY_TXT,
        border_color="#cbd5e1", border_width=1,
        corner_radius=4,
        scrollbar_button_color="#cbd5e1",
        scrollbar_button_hover_color=PRIMARY,
        state=state,
    )


def _terminal_entry(parent, width=None, **kw):
    kwargs = dict(
        fg_color=INPUT_BG,
        border_color="#cbd5e1", border_width=1,
        text_color=BODY_TXT,
        placeholder_text_color="#9ca3af",
        font=_f(12),
        corner_radius=4,
        height=36,
    )
    kwargs.update(kw)
    if width:
        kwargs["width"] = width
    return ctk.CTkEntry(parent, **kwargs)


def _btn(parent, text, cmd, style="green", width=130, height=36):
    cfg = {
        "green": dict(fg_color="#dcfce7", text_color=PRIMARY,   hover_color="#bbf7d0", border_color=PRIMARY),
        "blue":  dict(fg_color="#e0f2fe", text_color=BLUE,      hover_color="#bae6fd", border_color=BLUE),
        "amber": dict(fg_color="#fef3c7", text_color=AMBER,     hover_color="#fde68a", border_color=AMBER),
        "dim":   dict(fg_color="#f1f5f9", text_color="#64748b",  hover_color="#e2e8f0", border_color="#cbd5e1"),
    }[style]
    return ctk.CTkButton(
        parent, text=text, command=cmd,
        width=width, height=height,
        font=_f(12, bold=True),
        corner_radius=4, border_width=1, **cfg,
    )


class CertificatePage(ctk.CTkFrame):
    """Self-signed X.509 certificate generator."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._gen = CertificateGenerator()
        self._build_ui()

    def _build_ui(self) -> None:
        scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color="#cbd5e1",
            scrollbar_button_hover_color=PRIMARY,
        )
        scroll.grid(row=0, column=0, sticky="nsew", padx=26, pady=22)
        scroll.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            scroll, text="Certificates",
            font=_f(22, bold=True), text_color=PRIMARY,
        ).grid(row=0, column=0, sticky="w", pady=(4, 2))

        ctk.CTkLabel(
            scroll,
            text="Generate a self-signed X.509 certificate  —  RSA-2048 + SHA-256",
            font=_f(11), text_color=DIM_TXT,
        ).grid(row=1, column=0, sticky="w", pady=(0, 14))

        ctk.CTkFrame(scroll, height=1, corner_radius=0, fg_color=DIVIDER).grid(
            row=2, column=0, sticky="ew", pady=(0, 16)
        )

        # Parameters card
        param_card = ctk.CTkFrame(scroll, fg_color=BG_CARD,
                                   border_color=DIVIDER, border_width=1, corner_radius=8)
        param_card.grid(row=3, column=0, sticky="ew")
        param_card.grid_columnconfigure((1, 3), weight=1)

        bar = ctk.CTkFrame(param_card, fg_color="#f0fdf4", corner_radius=0, height=30)
        bar.grid(row=0, column=0, columnspan=4, sticky="ew")
        bar.grid_propagate(False)
        ctk.CTkLabel(bar, text="  Certificate Subject Parameters",
                      font=_f(10, bold=True), text_color=PRIMARY).grid(
            row=0, column=0, sticky="w", padx=8
        )

        fields = [
            ("Common Name (CN)", "Crypto App Pro"),
            ("Organization (O)", "Security Corp"),
        ]
        self._entries: dict[str, ctk.CTkEntry] = {}
        for col, (label, default) in enumerate(fields):
            pad_l = 14 if col == 0 else 10
            ctk.CTkLabel(param_card, text=label, font=_f(11),
                          text_color=DIM_TXT).grid(
                row=1, column=col * 2, sticky="w", padx=(pad_l, 4), pady=(12, 4)
            )
            entry = _terminal_entry(param_card)
            entry.insert(0, default)
            entry.grid(row=2, column=col * 2, sticky="ew", padx=(pad_l, 10), pady=(0, 4))
            self._entries[label] = entry

        ctk.CTkLabel(param_card, text="Country (C)", font=_f(11),
                      text_color=DIM_TXT).grid(row=3, column=0, sticky="w",
                                               padx=(14, 4), pady=(10, 4))
        self._country = _terminal_entry(param_card, width=80)
        self._country.insert(0, "US")
        self._country.grid(row=4, column=0, sticky="w", padx=(14, 10), pady=(0, 4))

        ctk.CTkLabel(param_card, text="Validity (days)", font=_f(11),
                      text_color=DIM_TXT).grid(row=3, column=2, sticky="w",
                                               padx=(10, 4), pady=(10, 4))
        self._validity = _terminal_entry(param_card, width=100)
        self._validity.insert(0, "365")
        self._validity.grid(row=4, column=2, sticky="w", padx=(10, 10), pady=(0, 4))

        gen_row = ctk.CTkFrame(param_card, fg_color="transparent")
        gen_row.grid(row=5, column=0, columnspan=4, sticky="w", padx=14, pady=(14, 14))
        _btn(gen_row, "Generate Certificate", self._generate,
             "amber", width=200, height=40).pack(side="left", padx=(0, 16))
        self._status_lbl = ctk.CTkLabel(
            gen_row, text="", font=_f(11, bold=True), text_color=DIM_TXT,
        )
        self._status_lbl.pack(side="left")

        # Info card
        info_card = ctk.CTkFrame(scroll, fg_color=BG_CARD,
                                  border_color=DIVIDER, border_width=1, corner_radius=8)
        info_card.grid(row=4, column=0, sticky="ew", pady=(16, 0))
        info_card.grid_columnconfigure(0, weight=1)

        bar2 = ctk.CTkFrame(info_card, fg_color="#f0fdf4", corner_radius=0, height=30)
        bar2.grid(row=0, column=0, sticky="ew")
        bar2.grid_propagate(False)
        ctk.CTkLabel(bar2, text="  Certificate Metadata",
                      font=_f(10, bold=True), text_color=PRIMARY).grid(
            row=0, column=0, sticky="w", padx=8
        )

        tbl = ctk.CTkFrame(info_card, fg_color="transparent")
        tbl.grid(row=1, column=0, sticky="ew", padx=14, pady=(8, 12))
        tbl.grid_columnconfigure(1, weight=1)

        self._info_labels: dict[str, ctk.CTkLabel] = {}
        for i, field in enumerate(["Subject", "Issuer", "Serial Number",
                                    "Not Before", "Not After", "Signature Algorithm"]):
            ctk.CTkLabel(tbl, text=f"{field}:", font=_f(11),
                          text_color=DIM_TXT).grid(row=i, column=0, sticky="w",
                                                   padx=(0, 14), pady=3)
            val = ctk.CTkLabel(tbl, text="—", font=_f(11),
                               text_color="#9ca3af", wraplength=520, justify="left")
            val.grid(row=i, column=1, sticky="w", pady=3)
            self._info_labels[field] = val

        # PEM card
        pem_card = ctk.CTkFrame(scroll, fg_color=BG_CARD,
                                 border_color=DIVIDER, border_width=1, corner_radius=8)
        pem_card.grid(row=5, column=0, sticky="ew", pady=(16, 0))
        pem_card.grid_columnconfigure(0, weight=1)

        bar3 = ctk.CTkFrame(pem_card, fg_color="#f0fdf4", corner_radius=0, height=30)
        bar3.grid(row=0, column=0, sticky="ew")
        bar3.grid_propagate(False)
        bar3.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(bar3, text="  PEM Data  —  X.509 Certificate",
                      font=_f(10, bold=True), text_color=PRIMARY).grid(
            row=0, column=0, sticky="w", padx=8
        )
        _btn(bar3, "Copy to Clipboard", self._copy_pem,
             "dim", width=150, height=22).grid(row=0, column=1, sticky="e", padx=6, pady=4)

        self._pem_box = _terminal_box(pem_card, 220, state="disabled")
        self._pem_box.grid(row=1, column=0, sticky="ew", padx=12, pady=(8, 12))

    def _generate(self) -> None:
        cn      = list(self._entries.values())[0].get().strip() or "Crypto App Pro"
        org     = list(self._entries.values())[1].get().strip() or "Security Corp"
        country = self._country.get().strip() or "US"
        if len(country) != 2:
            self._status_lbl.configure(
                text="Country must be a 2-letter ISO code (e.g. US).", text_color=ERR_RED
            )
            return
        try:
            days = int(self._validity.get().strip())
        except ValueError:
            self._status_lbl.configure(
                text="Validity must be an integer number of days.", text_color=ERR_RED
            )
            return
        try:
            self._status_lbl.configure(text="Generating…", text_color=DIM_TXT)
            self.update_idletasks()
            pem = self._gen.generate(common_name=cn, organization=org,
                                     country=country, validity_days=days)
            self._write(self._pem_box, pem)
            for field, value in self._gen.get_certificate_info().items():
                if field in self._info_labels:
                    self._info_labels[field].configure(text=value, text_color=BLUE)
            self._status_lbl.configure(
                text="Certificate generated successfully.", text_color=PRIMARY
            )
        except Exception as exc:
            self._status_lbl.configure(text=f"Error: {exc}", text_color=ERR_RED)

    def _copy_pem(self) -> None:
        pem = self._pem_box.get("1.0", "end").strip()
        if pem:
            self.clipboard_clear()
            self.clipboard_append(pem)
            self._status_lbl.configure(text="PEM copied to clipboard.", text_color=BLUE)

    @staticmethod
    def _write(box: ctk.CTkTextbox, text: str) -> None:
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", text)
        box.configure(state="disabled")
