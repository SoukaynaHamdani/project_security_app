import customtkinter as ctk
from core.signature import DigitalSigner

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


def _card_frame(parent, title=""):
    """Bordered terminal-window card. Returns (outer, inner)."""
    outer = ctk.CTkFrame(parent, fg_color=BG_PANEL,
                          border_color=NEON_GRN, border_width=1, corner_radius=2)
    outer.grid_columnconfigure(0, weight=1)
    if title:
        bar = ctk.CTkFrame(outer, fg_color="#001a08", corner_radius=0, height=28)
        bar.grid(row=0, column=0, sticky="ew")
        bar.grid_propagate(False)
        ctk.CTkLabel(bar, text=f"  >> {title}", font=_f(10, bold=True),
                      text_color=NEON_GRN).grid(row=0, column=0, sticky="w", padx=6)
    inner = ctk.CTkFrame(outer, fg_color="transparent")
    inner.grid(row=1, column=0, sticky="nsew", padx=12, pady=(8, 12))
    inner.grid_columnconfigure(0, weight=1)
    return outer, inner


class SignaturePage(ctk.CTkFrame):
    """RSA-PSS digital signature workflow."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._signer = DigitalSigner()
        self._last_signature: str | None = None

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
            scroll, text="[ DIGITAL SIGNATURES ]",
            font=_f(20, bold=True), text_color=NEON_GRN,
        ).grid(row=0, column=0, sticky="w", pady=(4, 2))

        ctk.CTkLabel(
            scroll,
            text="// RSA-2048/PSS — sign with private key, verify with public key. "
                 "Any message alteration breaks verification.",
            font=_f(11), text_color=DIM_GRN,
        ).grid(row=1, column=0, sticky="w", pady=(0, 14))

        ctk.CTkFrame(scroll, height=1, corner_radius=0, fg_color=RULE_GRN).grid(
            row=2, column=0, sticky="ew", pady=(0, 16)
        )

        # ── Public key card ───────────────────────────────────────────────────
        pk_card, pk_inner = _card_frame(scroll, "PUBLIC KEY  //  RSA-2048")
        pk_card.grid(row=3, column=0, sticky="ew")

        pk_hdr = ctk.CTkFrame(pk_inner, fg_color="transparent")
        pk_hdr.grid(row=0, column=0, sticky="ew")
        pk_hdr.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(pk_hdr, text="auto-generated at startup",
                      font=_f(10), text_color=DIM_GRN).grid(row=0, column=0, sticky="w")

        _btn(pk_hdr, "[ REGENERATE ]", self._regen_keys,
             "amber", width=150, height=30).grid(row=0, column=1, sticky="e")

        self._pk_box = _terminal_box(pk_inner, 130, state="disabled")
        self._pk_box.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        self._write(self._pk_box, self._signer.get_public_key_pem())

        # ── Message card ──────────────────────────────────────────────────────
        msg_card, msg_inner = _card_frame(scroll, "MESSAGE  //  INPUT / VERIFY")
        msg_card.grid(row=4, column=0, sticky="ew", pady=(14, 0))

        self._msg_input = _terminal_box(msg_inner, 90)
        self._msg_input.grid(row=0, column=0, sticky="ew")
        self._msg_input.insert("1.0", "This message is authentic and has not been tampered with.")

        btn_row = ctk.CTkFrame(msg_inner, fg_color="transparent")
        btn_row.grid(row=1, column=0, sticky="w", pady=(10, 0))

        _btn(btn_row, "[ SIGN MESSAGE ]",    self._sign,   "green", width=160).pack(side="left", padx=(0, 10))
        _btn(btn_row, "[ VERIFY SIGNATURE ]", self._verify, "blue",  width=180).pack(side="left")

        # Status line
        self._status_lbl = ctk.CTkLabel(
            msg_inner, text="",
            font=_f(11, bold=True), text_color=DIM_GRN,
        )
        self._status_lbl.grid(row=2, column=0, sticky="w", pady=(8, 0))

        # ── Signature output card ─────────────────────────────────────────────
        sig_card, sig_inner = _card_frame(scroll, "SIGNATURE OUTPUT  //  RSA-PSS / BASE64")
        sig_card.grid(row=5, column=0, sticky="ew", pady=(14, 0))

        self._sig_box = _terminal_box(sig_inner, 110, state="disabled")
        self._sig_box.grid(row=0, column=0, sticky="ew")

    # ── Actions ───────────────────────────────────────────────────────────────

    def _regen_keys(self) -> None:
        self._signer = DigitalSigner()
        self._last_signature = None
        self._write(self._pk_box, self._signer.get_public_key_pem())
        self._write(self._sig_box, "")
        self._status_lbl.configure(
            text="// NEW KEY PAIR GENERATED — PREVIOUS SIGNATURES INVALIDATED",
            text_color=AMBER,
        )

    def _sign(self) -> None:
        message = self._msg_input.get("1.0", "end").strip()
        if not message:
            self._status_lbl.configure(text="// ERROR: MESSAGE IS EMPTY", text_color=ERR_RED)
            return
        try:
            self._last_signature = self._signer.sign(message)
            self._write(self._sig_box, self._last_signature)
            self._status_lbl.configure(
                text="// [OK] MESSAGE SIGNED SUCCESSFULLY", text_color=NEON_GRN
            )
        except Exception as exc:
            self._status_lbl.configure(text=f"// SIGNING ERROR: {exc}", text_color=ERR_RED)

    def _verify(self) -> None:
        if self._last_signature is None:
            self._status_lbl.configure(
                text="// NO SIGNATURE TO VERIFY — SIGN A MESSAGE FIRST", text_color=DIM_GRN
            )
            return
        message = self._msg_input.get("1.0", "end").strip()
        valid = self._signer.verify(message, self._last_signature)
        if valid:
            self._status_lbl.configure(
                text="// [VERIFIED] SIGNATURE VALID — MESSAGE IS AUTHENTIC & UNALTERED",
                text_color=NEON_GRN,
            )
        else:
            self._status_lbl.configure(
                text="// [FAILED] SIGNATURE INVALID — MESSAGE TAMPERED OR KEY MISMATCH",
                text_color=ERR_RED,
            )

    @staticmethod
    def _write(box: ctk.CTkTextbox, text: str) -> None:
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", text)
        box.configure(state="disabled")
