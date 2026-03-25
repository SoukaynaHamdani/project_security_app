import customtkinter as ctk
from core.signature import DigitalSigner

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
SUCCESS  = "#0d7740"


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


def _card_frame(parent, title=""):
    outer = ctk.CTkFrame(parent, fg_color=BG_CARD,
                          border_color=DIVIDER, border_width=1, corner_radius=8)
    outer.grid_columnconfigure(0, weight=1)
    if title:
        bar = ctk.CTkFrame(outer, fg_color="#f0fdf4", corner_radius=0, height=30)
        bar.grid(row=0, column=0, sticky="ew")
        bar.grid_propagate(False)
        ctk.CTkLabel(bar, text=f"  {title}", font=_f(10, bold=True),
                      text_color=PRIMARY).grid(row=0, column=0, sticky="w", padx=8)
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
            scrollbar_button_color="#cbd5e1",
            scrollbar_button_hover_color=PRIMARY,
        )
        scroll.grid(row=0, column=0, sticky="nsew", padx=26, pady=22)
        scroll.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            scroll, text="Digital Signatures",
            font=_f(22, bold=True), text_color=PRIMARY,
        ).grid(row=0, column=0, sticky="w", pady=(4, 2))

        ctk.CTkLabel(
            scroll,
            text="RSA-2048 / PSS — sign with private key, verify with public key. "
                 "Any message alteration breaks verification.",
            font=_f(11), text_color=DIM_TXT,
        ).grid(row=1, column=0, sticky="w", pady=(0, 14))

        ctk.CTkFrame(scroll, height=1, corner_radius=0, fg_color=DIVIDER).grid(
            row=2, column=0, sticky="ew", pady=(0, 16)
        )

        # Public key card
        pk_card, pk_inner = _card_frame(scroll, "Public Key  —  RSA-2048 (auto-generated)")
        pk_card.grid(row=3, column=0, sticky="ew")

        pk_hdr = ctk.CTkFrame(pk_inner, fg_color="transparent")
        pk_hdr.grid(row=0, column=0, sticky="ew")
        pk_hdr.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(pk_hdr, text="Generated at startup",
                      font=_f(10), text_color=DIM_TXT).grid(row=0, column=0, sticky="w")
        _btn(pk_hdr, "Regenerate", self._regen_keys,
             "amber", width=120, height=30).grid(row=0, column=1, sticky="e")

        self._pk_box = _terminal_box(pk_inner, 130, state="disabled")
        self._pk_box.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        self._write(self._pk_box, self._signer.get_public_key_pem())

        # Message card
        msg_card, msg_inner = _card_frame(scroll, "Message  —  Input / Verify")
        msg_card.grid(row=4, column=0, sticky="ew", pady=(14, 0))

        self._msg_input = _terminal_box(msg_inner, 90)
        self._msg_input.grid(row=0, column=0, sticky="ew")
        self._msg_input.insert("1.0", "This message is authentic and has not been tampered with.")

        btn_row = ctk.CTkFrame(msg_inner, fg_color="transparent")
        btn_row.grid(row=1, column=0, sticky="w", pady=(10, 0))
        _btn(btn_row, "Sign Message",      self._sign,   "green", width=150).pack(side="left", padx=(0, 10))
        _btn(btn_row, "Verify Signature",  self._verify, "blue",  width=160).pack(side="left")

        self._status_lbl = ctk.CTkLabel(
            msg_inner, text="", font=_f(11, bold=True), text_color=DIM_TXT,
        )
        self._status_lbl.grid(row=2, column=0, sticky="w", pady=(8, 0))

        # Signature output card
        sig_card, sig_inner = _card_frame(scroll, "Signature Output  —  RSA-PSS / Base64")
        sig_card.grid(row=5, column=0, sticky="ew", pady=(14, 0))
        self._sig_box = _terminal_box(sig_inner, 110, state="disabled")
        self._sig_box.grid(row=0, column=0, sticky="ew")

    def _regen_keys(self) -> None:
        self._signer = DigitalSigner()
        self._last_signature = None
        self._write(self._pk_box, self._signer.get_public_key_pem())
        self._write(self._sig_box, "")
        self._status_lbl.configure(
            text="New key pair generated. Previous signatures are invalidated.", text_color=AMBER
        )

    def _sign(self) -> None:
        message = self._msg_input.get("1.0", "end").strip()
        if not message:
            self._status_lbl.configure(text="Error: message is empty.", text_color=ERR_RED)
            return
        try:
            self._last_signature = self._signer.sign(message)
            self._write(self._sig_box, self._last_signature)
            self._status_lbl.configure(text="Message signed successfully.", text_color=PRIMARY)
        except Exception as exc:
            self._status_lbl.configure(text=f"Signing error: {exc}", text_color=ERR_RED)

    def _verify(self) -> None:
        if self._last_signature is None:
            self._status_lbl.configure(
                text="No signature to verify — sign a message first.", text_color=DIM_TXT
            )
            return
        message = self._msg_input.get("1.0", "end").strip()
        valid = self._signer.verify(message, self._last_signature)
        if valid:
            self._status_lbl.configure(
                text="✓  Signature VALID — message is authentic and unaltered.", text_color=SUCCESS
            )
        else:
            self._status_lbl.configure(
                text="✗  Signature INVALID — message tampered or key mismatch.", text_color=ERR_RED
            )

    @staticmethod
    def _write(box: ctk.CTkTextbox, text: str) -> None:
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", text)
        box.configure(state="disabled")
