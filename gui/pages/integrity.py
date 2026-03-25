import customtkinter as ctk
from core.hashing import SHA256Hasher

# ── Hacker Terminal Palette ───────────────────────────────────────────────────
BG_VOID   = "#000000"
BG_PANEL  = "#0d0d0d"
NEON_GRN  = "#00FF41"
CYBER_BLU = "#00F0FF"
AMBER     = "#FFB000"
DIM_GRN   = "#005c16"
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
        "amber": dict(fg_color="#1a0d00", text_color=AMBER,      hover_color="#2d1500", border_color=AMBER),
        "dim":   dict(fg_color="#0a0a0a", text_color="#555555",   hover_color="#111111", border_color="#2a2a2a"),
    }[style]
    return ctk.CTkButton(
        parent, text=text, command=cmd,
        width=width, height=height,
        font=_f(12, bold=True),
        corner_radius=2, border_width=1, **cfg,
    )


class IntegrityPage(ctk.CTkFrame):
    """SHA-256 message digest tool."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

    def _build_ui(self) -> None:
        outer = ctk.CTkFrame(self, fg_color="transparent")
        outer.grid(row=0, column=0, sticky="nsew", padx=26, pady=22)
        outer.grid_columnconfigure(0, weight=1)

        # ── Page header ───────────────────────────────────────────────────────
        ctk.CTkLabel(
            outer, text="[ INTEGRITY ]",
            font=_f(20, bold=True), text_color=NEON_GRN,
        ).grid(row=0, column=0, sticky="w", pady=(4, 2))

        ctk.CTkLabel(
            outer,
            text="// Generate a SHA-256 digest — any single-bit change in input "
                 "produces a completely different hash",
            font=_f(11), text_color=DIM_GRN,
        ).grid(row=1, column=0, sticky="w", pady=(0, 14))

        ctk.CTkFrame(outer, height=1, corner_radius=0, fg_color=RULE_GRN).grid(
            row=2, column=0, sticky="ew", pady=(0, 16)
        )

        # ── Input card ────────────────────────────────────────────────────────
        in_card = ctk.CTkFrame(outer, fg_color=BG_PANEL,
                                border_color=NEON_GRN, border_width=1, corner_radius=2)
        in_card.grid(row=3, column=0, sticky="ew")
        in_card.grid_columnconfigure(0, weight=1)

        # Card title bar
        bar = ctk.CTkFrame(in_card, fg_color="#001a08", corner_radius=0, height=28)
        bar.grid(row=0, column=0, sticky="ew")
        bar.grid_propagate(False)
        ctk.CTkLabel(bar, text="  >> INPUT MESSAGE", font=_f(10, bold=True),
                      text_color=NEON_GRN).grid(row=0, column=0, sticky="w", padx=6)

        self._input = _terminal_box(in_card, 120)
        self._input.grid(row=1, column=0, sticky="ew", padx=12, pady=(8, 4))
        self._input.insert("1.0", "The quick brown fox jumps over the lazy dog")

        btn_row = ctk.CTkFrame(in_card, fg_color="transparent")
        btn_row.grid(row=2, column=0, sticky="w", padx=12, pady=(6, 12))

        _btn(btn_row, "[ GENERATE SHA-256 HASH ]", self._hash,
             "green", width=230, height=38).pack(side="left", padx=(0, 10))
        _btn(btn_row, "[ CLEAR ]", self._clear,
             "dim", width=100, height=38).pack(side="left")

        # ── Output card ───────────────────────────────────────────────────────
        out_card = ctk.CTkFrame(outer, fg_color=BG_PANEL,
                                 border_color=NEON_GRN, border_width=1, corner_radius=2)
        out_card.grid(row=4, column=0, sticky="ew", pady=(16, 0))
        out_card.grid_columnconfigure(0, weight=1)

        bar2 = ctk.CTkFrame(out_card, fg_color="#001a08", corner_radius=0, height=28)
        bar2.grid(row=0, column=0, sticky="ew")
        bar2.grid_propagate(False)
        ctk.CTkLabel(bar2, text="  >> DIGEST OUTPUT", font=_f(10, bold=True),
                      text_color=NEON_GRN).grid(row=0, column=0, sticky="w", padx=6)

        # Hex
        ctk.CTkLabel(out_card, text="  HEXADECIMAL (64 chars)", font=_f(10),
                      text_color=DIM_GRN).grid(row=1, column=0, sticky="w",
                                               padx=12, pady=(8, 2))
        self._hex_box = _terminal_box(out_card, 44, state="disabled")
        self._hex_box.grid(row=2, column=0, sticky="ew", padx=12)

        # Meta badges
        meta_row = ctk.CTkFrame(out_card, fg_color="transparent")
        meta_row.grid(row=3, column=0, sticky="w", padx=12, pady=(6, 0))

        self._len_badge = ctk.CTkLabel(meta_row, text="", font=_f(10), text_color=CYBER_BLU)
        self._len_badge.pack(side="left", padx=(0, 20))
        self._bits_badge = ctk.CTkLabel(meta_row, text="", font=_f(10), text_color=CYBER_BLU)
        self._bits_badge.pack(side="left")

        # Base64
        ctk.CTkLabel(out_card, text="  BASE64 (44 chars)", font=_f(10),
                      text_color=DIM_GRN).grid(row=4, column=0, sticky="w",
                                               padx=12, pady=(12, 2))
        self._b64_box = _terminal_box(out_card, 44, state="disabled")
        self._b64_box.grid(row=5, column=0, sticky="ew", padx=12, pady=(0, 12))

    # ── Actions ───────────────────────────────────────────────────────────────

    def _hash(self) -> None:
        data = self._input.get("1.0", "end").strip()
        if not data:
            self._write(self._hex_box, "Error: Input is empty.")
            return
        hex_digest = SHA256Hasher.hash(data)
        b64_digest  = SHA256Hasher.hash_b64(data)

        self._write(self._hex_box, hex_digest)
        self._write(self._b64_box, b64_digest)
        self._len_badge.configure(text=f"LENGTH: {len(hex_digest)} HEX CHARS")
        self._bits_badge.configure(text="256 BITS  |  32 BYTES")

    def _clear(self) -> None:
        self._input.delete("1.0", "end")
        self._write(self._hex_box, "")
        self._write(self._b64_box, "")
        self._len_badge.configure(text="")
        self._bits_badge.configure(text="")

    @staticmethod
    def _write(box: ctk.CTkTextbox, text: str) -> None:
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", text)
        box.configure(state="disabled")
