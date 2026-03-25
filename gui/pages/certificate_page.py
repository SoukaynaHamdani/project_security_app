import customtkinter as ctk
from core.certificate import CertificateGenerator

# ── Hacker Terminal Palette ───────────────────────────────────────────────────
BG_VOID   = "#000000"
BG_PANEL  = "#0d0d0d"
NEON_GRN  = "#00FF41"
CYBER_BLU = "#00F0FF"
AMBER     = "#FFB000"
DIM_GRN   = "#005c16"
ERR_RED   = "#FF0040"
RULE_GRN  = "#003310"


def _f(size=12, bold=False):
    return ctk.CTkFont(family="Consolas", size=size, weight="bold" if bold else "normal")


def _terminal_box(parent, height, state="normal"):
    return ctk.CTkTextbox(
        parent, height=height,
        font=_f(11), fg_color=BG_VOID,
        text_color=NEON_GRN,
        border_color=NEON_GRN, border_width=1,
        corner_radius=2,
        scrollbar_button_color=DIM_GRN,
        scrollbar_button_hover_color=NEON_GRN,
        state=state,
    )


def _terminal_entry(parent, width=None, **kw):
    kwargs = dict(
        fg_color=BG_VOID,
        border_color=NEON_GRN, border_width=1,
        text_color=NEON_GRN,
        placeholder_text_color=DIM_GRN,
        font=_f(12),
        corner_radius=2,
        height=36,
    )
    kwargs.update(kw)
    if width:
        kwargs["width"] = width
    return ctk.CTkEntry(parent, **kwargs)


def _btn(parent, text, cmd, style="green", width=130, height=36):
    cfg = {
        "green": dict(fg_color="#001a08", text_color=NEON_GRN,  hover_color="#002d0f", border_color=NEON_GRN),
        "blue":  dict(fg_color="#000d1a", text_color=CYBER_BLU, hover_color="#001829", border_color=CYBER_BLU),
        "amber": dict(fg_color="#1a0d00", text_color=AMBER,      hover_color="#2d1500", border_color=AMBER),
        "dim":   dict(fg_color="#0a0a0a", text_color="#555555",   hover_color="#111111", border_color="#2a2a2a"),
    }[style]
    return ctk.CTkButton(
        parent, text=text, command=cmd,
        width=width, height=height,
        font=_f(12, bold=True),
        corner_radius=2, border_width=1, **cfg,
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
            scrollbar_button_color=DIM_GRN,
            scrollbar_button_hover_color=NEON_GRN,
        )
        scroll.grid(row=0, column=0, sticky="nsew", padx=26, pady=22)
        scroll.grid_columnconfigure(0, weight=1)

        # ── Page header ───────────────────────────────────────────────────────
        ctk.CTkLabel(
            scroll, text="[ CERTIFICATES ]",
            font=_f(20, bold=True), text_color=NEON_GRN,
        ).grid(row=0, column=0, sticky="w", pady=(4, 2))

        ctk.CTkLabel(
            scroll,
            text="// Generate a self-signed X.509 certificate  //  RSA-2048 + SHA-256",
            font=_f(11), text_color=DIM_GRN,
        ).grid(row=1, column=0, sticky="w", pady=(0, 14))

        ctk.CTkFrame(scroll, height=1, corner_radius=0, fg_color=RULE_GRN).grid(
            row=2, column=0, sticky="ew", pady=(0, 16)
        )

        # ── Parameters card ───────────────────────────────────────────────────
        param_card = ctk.CTkFrame(scroll, fg_color=BG_PANEL,
                                   border_color=NEON_GRN, border_width=1, corner_radius=2)
        param_card.grid(row=3, column=0, sticky="ew")
        param_card.grid_columnconfigure((1, 3), weight=1)

        # Card title bar
        bar = ctk.CTkFrame(param_card, fg_color="#001a08", corner_radius=0, height=28)
        bar.grid(row=0, column=0, columnspan=4, sticky="ew")
        bar.grid_propagate(False)
        ctk.CTkLabel(bar, text="  >> CERTIFICATE SUBJECT PARAMETERS",
                      font=_f(10, bold=True), text_color=NEON_GRN).grid(
            row=0, column=0, sticky="w", padx=6
        )

        fields = [
            ("Common Name (CN)", "Crypto App Pro"),
            ("Organization (O)", "Security Corp"),
        ]
        self._entries: dict[str, ctk.CTkEntry] = {}

        for col, (label, default) in enumerate(fields):
            pad_l = 14 if col == 0 else 10
            ctk.CTkLabel(param_card, text=f"  {label}", font=_f(11),
                          text_color=DIM_GRN).grid(
                row=1, column=col * 2, sticky="w",
                padx=(pad_l, 4), pady=(12, 4)
            )
            entry = _terminal_entry(param_card)
            entry.insert(0, default)
            entry.grid(row=2, column=col * 2, sticky="ew",
                        padx=(pad_l, 10), pady=(0, 4))
            self._entries[label] = entry

        # Country + Validity
        ctk.CTkLabel(param_card, text="  Country (C)", font=_f(11),
                      text_color=DIM_GRN).grid(row=3, column=0, sticky="w",
                                               padx=(14, 4), pady=(10, 4))
        self._country = _terminal_entry(param_card, width=80)
        self._country.insert(0, "US")
        self._country.grid(row=4, column=0, sticky="w", padx=(14, 10), pady=(0, 4))

        ctk.CTkLabel(param_card, text="  Validity (days)", font=_f(11),
                      text_color=DIM_GRN).grid(row=3, column=2, sticky="w",
                                               padx=(10, 4), pady=(10, 4))
        self._validity = _terminal_entry(param_card, width=100)
        self._validity.insert(0, "365")
        self._validity.grid(row=4, column=2, sticky="w", padx=(10, 10), pady=(0, 4))

        # Generate button row
        gen_row = ctk.CTkFrame(param_card, fg_color="transparent")
        gen_row.grid(row=5, column=0, columnspan=4, sticky="w", padx=14, pady=(14, 14))

        _btn(gen_row, "[ GENERATE CERTIFICATE ]", self._generate,
             "amber", width=230, height=42).pack(side="left", padx=(0, 16))

        self._status_lbl = ctk.CTkLabel(
            gen_row, text="", font=_f(11, bold=True), text_color=DIM_GRN,
        )
        self._status_lbl.pack(side="left")

        # ── Certificate info card ─────────────────────────────────────────────
        info_card = ctk.CTkFrame(scroll, fg_color=BG_PANEL,
                                  border_color=NEON_GRN, border_width=1, corner_radius=2)
        info_card.grid(row=4, column=0, sticky="ew", pady=(16, 0))
        info_card.grid_columnconfigure(0, weight=1)

        bar2 = ctk.CTkFrame(info_card, fg_color="#001a08", corner_radius=0, height=28)
        bar2.grid(row=0, column=0, sticky="ew")
        bar2.grid_propagate(False)
        ctk.CTkLabel(bar2, text="  >> CERTIFICATE METADATA",
                      font=_f(10, bold=True), text_color=NEON_GRN).grid(
            row=0, column=0, sticky="w", padx=6
        )

        tbl = ctk.CTkFrame(info_card, fg_color="transparent")
        tbl.grid(row=1, column=0, sticky="ew", padx=14, pady=(8, 12))
        tbl.grid_columnconfigure(1, weight=1)

        self._info_labels: dict[str, ctk.CTkLabel] = {}
        fields_list = ["Subject", "Issuer", "Serial Number",
                        "Not Before", "Not After", "Signature Algorithm"]
        for i, field in enumerate(fields_list):
            ctk.CTkLabel(tbl, text=f"{field}:", font=_f(11),
                          text_color=DIM_GRN).grid(row=i, column=0, sticky="w",
                                                   padx=(0, 14), pady=3)
            val = ctk.CTkLabel(tbl, text="—", font=_f(11),
                               text_color="#333333",
                               wraplength=520, justify="left")
            val.grid(row=i, column=1, sticky="w", pady=3)
            self._info_labels[field] = val

        # ── PEM output card ───────────────────────────────────────────────────
        pem_card = ctk.CTkFrame(scroll, fg_color=BG_PANEL,
                                 border_color=NEON_GRN, border_width=1, corner_radius=2)
        pem_card.grid(row=5, column=0, sticky="ew", pady=(16, 0))
        pem_card.grid_columnconfigure(0, weight=1)

        bar3 = ctk.CTkFrame(pem_card, fg_color="#001a08", corner_radius=0, height=28)
        bar3.grid(row=0, column=0, sticky="ew")
        bar3.grid_propagate(False)
        bar3.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(bar3, text="  >> PEM DATA  //  X.509 CERTIFICATE",
                      font=_f(10, bold=True), text_color=NEON_GRN).grid(
            row=0, column=0, sticky="w", padx=6
        )
        _btn(bar3, "[ COPY TO CLIPBOARD ]", self._copy_pem,
             "dim", width=170, height=22).grid(row=0, column=1, sticky="e", padx=6, pady=3)

        self._pem_box = _terminal_box(pem_card, 220, state="disabled")
        self._pem_box.grid(row=1, column=0, sticky="ew", padx=12, pady=(8, 12))

    # ── Actions ───────────────────────────────────────────────────────────────

    def _generate(self) -> None:
        cn      = list(self._entries.values())[0].get().strip() or "Crypto App Pro"
        org     = list(self._entries.values())[1].get().strip() or "Security Corp"
        country = self._country.get().strip() or "US"

        if len(country) != 2:
            self._status_lbl.configure(
                text="// ERROR: COUNTRY MUST BE 2-LETTER ISO CODE", text_color=ERR_RED
            )
            return

        try:
            days = int(self._validity.get().strip())
        except ValueError:
            self._status_lbl.configure(
                text="// ERROR: VALIDITY MUST BE AN INTEGER", text_color=ERR_RED
            )
            return

        try:
            self._status_lbl.configure(text="// GENERATING…", text_color=AMBER)
            self.update_idletasks()

            pem = self._gen.generate(common_name=cn, organization=org,
                                     country=country, validity_days=days)

            self._write(self._pem_box, pem)

            for field, value in self._gen.get_certificate_info().items():
                if field in self._info_labels:
                    self._info_labels[field].configure(
                        text=value, text_color=CYBER_BLU
                    )

            self._status_lbl.configure(
                text="// [OK] CERTIFICATE GENERATED SUCCESSFULLY", text_color=NEON_GRN
            )
        except Exception as exc:
            self._status_lbl.configure(text=f"// ERROR: {exc}", text_color=ERR_RED)

    def _copy_pem(self) -> None:
        pem = self._pem_box.get("1.0", "end").strip()
        if pem:
            self.clipboard_clear()
            self.clipboard_append(pem)
            self._status_lbl.configure(
                text="// [OK] PEM COPIED TO CLIPBOARD", text_color=CYBER_BLU
            )

    @staticmethod
    def _write(box: ctk.CTkTextbox, text: str) -> None:
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", text)
        box.configure(state="disabled")
