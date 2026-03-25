import customtkinter as ctk
from core.hashing import AESCipher
from core.asymmetric import RSACipher

# ── Hacker Terminal Palette ───────────────────────────────────────────────────
BG_VOID   = "#000000"
BG_PANEL  = "#0d0d0d"
NEON_GRN  = "#00FF41"
CYBER_BLU = "#00F0FF"
AMBER     = "#FFB000"
DIM_GRN   = "#005c16"
ERR_RED   = "#FF0040"
RULE_GRN  = "#003310"


# ── Shared helpers ────────────────────────────────────────────────────────────

def _f(size=12, bold=False):
    return ctk.CTkFont(family="Consolas", size=size, weight="bold" if bold else "normal")


def _terminal_box(parent, height, state="normal"):
    """Terminal-style CTkTextbox: black bg, neon green border + text."""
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
    """Console-style button: near-square corners, coloured border."""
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


def _card(parent, title=""):
    """Bordered terminal-window card. Returns (card_frame, inner_frame)."""
    outer = ctk.CTkFrame(parent, fg_color=BG_PANEL,
                          border_color=NEON_GRN, border_width=1, corner_radius=2)
    outer.grid_columnconfigure(0, weight=1)
    if title:
        bar = ctk.CTkFrame(outer, fg_color="#001a08", corner_radius=0, height=28)
        bar.grid(row=0, column=0, sticky="ew")
        bar.grid_propagate(False)
        bar.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(bar, text=f"  >> {title}", font=_f(10, bold=True),
                      text_color=NEON_GRN).grid(row=0, column=0, sticky="w", padx=6, pady=0)
    inner = ctk.CTkFrame(outer, fg_color="transparent")
    inner.grid(row=1, column=0, sticky="nsew", padx=12, pady=(8, 12))
    inner.grid_columnconfigure(0, weight=1)
    return outer, inner


# ─────────────────────────────────────────────────────────────────────────────

class ConfidentialityPage(ctk.CTkFrame):
    """AES-256-GCM and RSA-2048/OAEP encryption demo."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._aes = AESCipher()
        self._rsa = RSACipher()
        self._aes_last: tuple[str, str] | None = None
        self._rsa_last: str | None = None

        self._build_ui()

    # ── UI ────────────────────────────────────────────────────────────────────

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
            scroll, text="[ CONFIDENTIALITY ]",
            font=_f(20, bold=True), text_color=NEON_GRN,
        ).grid(row=0, column=0, sticky="w", pady=(4, 2))

        ctk.CTkLabel(
            scroll,
            text="// Encrypt & decrypt using AES-256-GCM (symmetric) or RSA-2048/OAEP (asymmetric)",
            font=_f(11), text_color=DIM_GRN,
        ).grid(row=1, column=0, sticky="w", pady=(0, 16))

        ctk.CTkFrame(scroll, height=1, corner_radius=0, fg_color=RULE_GRN).grid(
            row=2, column=0, sticky="ew", pady=(0, 16)
        )

        # ── Tabs ──────────────────────────────────────────────────────────────
        tabs = ctk.CTkTabview(
            scroll,
            fg_color=BG_PANEL,
            segmented_button_fg_color=BG_VOID,
            segmented_button_selected_color="#001a08",
            segmented_button_selected_hover_color="#002d0f",
            segmented_button_unselected_color=BG_VOID,
            segmented_button_unselected_hover_color="#0a0a0a",
            text_color=NEON_GRN,
            corner_radius=2,
        )
        tabs.grid(row=3, column=0, sticky="ew")
        tabs._segmented_button.configure(font=_f(12, bold=True))

        self._build_aes_tab(tabs.add("  AES-256-GCM  "))
        self._build_rsa_tab(tabs.add("  RSA-2048 / OAEP  "))

    # ── AES Tab ───────────────────────────────────────────────────────────────

    def _build_aes_tab(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure(0, weight=1)

        # Input card
        in_card, in_inner = _card(parent, "PLAINTEXT INPUT")
        in_card.grid(row=0, column=0, sticky="ew", pady=(12, 0))

        self._aes_input = _terminal_box(in_inner, 90)
        self._aes_input.grid(row=0, column=0, sticky="ew")
        self._aes_input.insert("1.0", "Hello, Crypto App Pro!")

        # Key info bar
        key_bar = ctk.CTkFrame(parent, fg_color="#001a08",
                                border_color=DIM_GRN, border_width=1, corner_radius=2)
        key_bar.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        key_bar.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(key_bar, text="  ACTIVE KEY:", font=_f(10),
                      text_color=DIM_GRN).grid(row=0, column=0, padx=(8, 4), pady=6)
        self._aes_key_lbl = ctk.CTkLabel(
            key_bar, text=self._key_preview(), font=_f(10), text_color=CYBER_BLU,
        )
        self._aes_key_lbl.grid(row=0, column=1, sticky="w", pady=6)

        # Buttons
        btn_row = ctk.CTkFrame(parent, fg_color="transparent")
        btn_row.grid(row=2, column=0, sticky="w", pady=12)

        _btn(btn_row, "[ ENCRYPT ]",  self._aes_encrypt, "green",  width=130).pack(side="left", padx=(0, 8))
        _btn(btn_row, "[ DECRYPT ]",  self._aes_decrypt, "blue",   width=130).pack(side="left", padx=(0, 8))
        _btn(btn_row, "[ NEW KEY ]",  self._aes_new_key, "amber",  width=120).pack(side="left")

        # Output card
        out_card, out_inner = _card(parent, "OUTPUT BUFFER")
        out_card.grid(row=3, column=0, sticky="ew", pady=(0, 16))

        self._aes_out = _terminal_box(out_inner, 160, state="disabled")
        self._aes_out.grid(row=0, column=0, sticky="ew")

    # ── RSA Tab ───────────────────────────────────────────────────────────────

    def _build_rsa_tab(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure(0, weight=1)

        # Generate keys row
        gen_row = ctk.CTkFrame(parent, fg_color="transparent")
        gen_row.grid(row=0, column=0, sticky="w", pady=(14, 12))

        _btn(gen_row, "[ GENERATE RSA KEY PAIR ]", self._rsa_gen_keys,
             "amber", width=220).pack(side="left")

        self._rsa_status = ctk.CTkLabel(
            gen_row, text="  //  NO KEY PAIR LOADED",
            font=_f(11), text_color=DIM_GRN,
        )
        self._rsa_status.pack(side="left")

        # Input card
        in_card, in_inner = _card(parent, "PLAINTEXT INPUT")
        in_card.grid(row=1, column=0, sticky="ew")

        self._rsa_input = _terminal_box(in_inner, 80)
        self._rsa_input.grid(row=0, column=0, sticky="ew")
        self._rsa_input.insert("1.0", "Confidential RSA message!")

        # Buttons
        btn_row = ctk.CTkFrame(parent, fg_color="transparent")
        btn_row.grid(row=2, column=0, sticky="w", pady=12)

        _btn(btn_row, "[ ENCRYPT ]", self._rsa_encrypt, "green", width=130).pack(side="left", padx=(0, 8))
        _btn(btn_row, "[ DECRYPT ]", self._rsa_decrypt, "blue",  width=130).pack(side="left")

        # Output card
        out_card, out_inner = _card(parent, "OUTPUT BUFFER")
        out_card.grid(row=3, column=0, sticky="ew", pady=(0, 16))

        self._rsa_out = _terminal_box(out_inner, 200, state="disabled")
        self._rsa_out.grid(row=0, column=0, sticky="ew")

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _key_preview(self) -> str:
        full = self._aes.get_key_b64()
        return full[:44] + "…"

    @staticmethod
    def _write(box: ctk.CTkTextbox, text: str) -> None:
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", text)
        box.configure(state="disabled")

    # ── AES actions ───────────────────────────────────────────────────────────

    def _aes_encrypt(self) -> None:
        plaintext = self._aes_input.get("1.0", "end").strip()
        if not plaintext:
            self._write(self._aes_out, "Error: Input is empty.")
            return
        try:
            ct, nonce = self._aes.encrypt(plaintext)
            self._aes_last = (ct, nonce)
            self._write(
                self._aes_out,
                f"[AES-256-GCM Encryption]\n\n"
                f"Ciphertext (Base64):\n{ct}\n\n"
                f"Nonce (Base64):\n{nonce}",
            )
        except Exception as exc:
            self._write(self._aes_out, f"Encryption error: {exc}")

    def _aes_decrypt(self) -> None:
        if self._aes_last is None:
            self._write(self._aes_out, "Nothing to decrypt — encrypt something first.")
            return
        try:
            ct, nonce = self._aes_last
            plaintext = self._aes.decrypt(ct, nonce)
            self._write(self._aes_out, f"[AES-256-GCM Decryption]\n\nPlaintext:\n{plaintext}")
        except Exception as exc:
            self._write(self._aes_out, f"Decryption error: {exc}")

    def _aes_new_key(self) -> None:
        self._aes = AESCipher()
        self._aes_last = None
        self._aes_key_lbl.configure(text=self._key_preview())
        self._write(self._aes_out, "New AES-256 key generated. Previous ciphertext is now invalid.")

    # ── RSA actions ───────────────────────────────────────────────────────────

    def _rsa_gen_keys(self) -> None:
        try:
            self._rsa.generate_keys()
            self._rsa_last = None
            self._rsa_status.configure(text="  //  RSA-2048 KEY PAIR READY", text_color=CYBER_BLU)
            self._write(
                self._rsa_out,
                f"[RSA-2048 Key Pair Generated]\n\nPublic Key:\n{self._rsa.get_public_key_pem()}",
            )
        except Exception as exc:
            self._write(self._rsa_out, f"Key generation error: {exc}")

    def _rsa_encrypt(self) -> None:
        plaintext = self._rsa_input.get("1.0", "end").strip()
        if not plaintext:
            self._write(self._rsa_out, "Error: Input is empty.")
            return
        try:
            ct = self._rsa.encrypt(plaintext)
            self._rsa_last = ct
            self._write(self._rsa_out, f"[RSA-OAEP Encryption]\n\nCiphertext (Base64):\n{ct}")
        except ValueError as exc:
            self._write(self._rsa_out, f"Error: {exc}")
        except Exception as exc:
            self._write(self._rsa_out, f"Encryption error: {exc}")

    def _rsa_decrypt(self) -> None:
        if self._rsa_last is None:
            self._write(self._rsa_out, "Nothing to decrypt — encrypt something first.")
            return
        try:
            plaintext = self._rsa.decrypt(self._rsa_last)
            self._write(self._rsa_out, f"[RSA-OAEP Decryption]\n\nPlaintext:\n{plaintext}")
        except Exception as exc:
            self._write(self._rsa_out, f"Decryption error: {exc}")
