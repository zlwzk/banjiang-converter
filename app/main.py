# -*- coding: utf-8 -*-
"""现在就出发 · 散装英语转换器 —— 桌面软件主入口

同一主对话框，顶部按钮切换用法：散装转换 / 正常翻译 / 背词学习 / 猜词挑战 /
记录收藏 / 我的词库 / 成就墙。重点仍是散装谐音拼装。
"""
import os
import sys
import re
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog

import converter
import phrase_db
import tts
import card
import store
import theme
import logger
import backtranslate
import daily
import achievements
import translate
import vocab
import srs
from quiz import Quiz

FONT = "Microsoft YaHei"

MODES = [
    ("banjiang", "🎤 散装转换"),
    ("normal", "🌐 正常翻译"),
    ("vocab", "📚 背词学习"),
    ("quiz", "🎯 猜词挑战"),
    ("record", "📜 记录收藏"),
    ("db", "🗂️ 我的词库"),
    ("achv", "🏅 成就墙"),
]


def _resource(name: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


def _stickers_dir() -> str:
    """贴纸资源目录：打包后在 _MEIPASS/assets/stickers，开发态在项目根 assets/stickers。"""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return os.path.join(meipass, "assets", "stickers")
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "stickers")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.theme_name = store.get_theme()
        self.c = theme.colors(self.theme_name)
        self.blocks = []
        self.current_zh = ""
        self.current_en = ""
        self.current_normal = ""
        self.last_lines = []
        self.quiz = None
        # 背词学习状态
        self.vocab_unit = "all"
        self.vocab_words = vocab.words_by_unit("all")
        self.vocab_idx = 0
        self.vq_type = "choice"
        self.vq_current = None
        self.vq_options = []
        self.vq_score_n = 0
        self.vq_total = 0

        self.title("现在就出发 · 散装英语转换器")
        self._set_window_icon()
        self.geometry("1040x880")
        self.minsize(920, 760)
        self.configure(bg=self.c["bg"])

        self.report_callback_exception = self._on_crash
        self._setup_style()
        self._build_header()
        self._build_mode_bar()
        self._build_shared_input()
        self.container = tk.Frame(self, bg=self.c["bg"])
        self.container.pack(fill="both", expand=True, padx=24, pady=8)
        self.pages = {}
        self._build_all_pages()
        self._switch_mode("banjiang")
        logger.info(f"程序启动完成 · Python {sys.version.split()[0]} · {sys.platform} · 主题 {self.theme_name}")

    # ---------- 基础 ----------
    def _set_window_icon(self):
        try:
            ico = _resource("app.ico")
            if os.path.exists(ico):
                self.iconbitmap(ico)
        except Exception:
            pass

    def _on_crash(self, exc, val, tb):
        logger.exception(val, "未捕获异常")
        messagebox.showerror("出错了", f"发生异常，已记录到日志：\n{val}")

    def _setup_style(self):
        st = ttk.Style(self)
        st.theme_use("clam")
        c = self.c
        st.configure(".", font=(FONT, 11), background=c["bg"], foreground=c["ink"])
        st.configure("TButton", padding=(13, 8))
        st.configure("Primary.TButton", background=c["brand"], foreground="#fff", font=(FONT, 11, "bold"))
        st.map("Primary.TButton", background=[("active", c["brand2"])])
        st.configure("Ghost.TButton", background=c["soft"], foreground=c["brand"])
        st.map("Ghost.TButton", background=[("active", c["line"])])
        st.configure("TLabel", background=c["bg"])
        st.configure("Treeview", rowheight=30, font=(FONT, 10), background=c["card"], fieldbackground=c["card"])
        st.configure("Treeview.Heading", font=(FONT, 10, "bold"), background=c["soft"], foreground=c["sub"])
        st.configure("TCombobox", fieldbackground=c["input"], background=c["soft"])

    def _build_header(self):
        c = self.c
        head = tk.Frame(self, bg=c["bg"])
        head.pack(fill="x", padx=24, pady=(18, 6))
        self.head = head
        left = tk.Frame(head, bg=c["bg"])
        left.pack(side="left", anchor="w")
        tk.Label(left, text="现在就出发 · 语言转换器", font=(FONT, 22, "bold"),
                 fg=c["ink"], bg=c["bg"]).pack(anchor="w")
        tk.Label(left, text="别管单词意思，大声念出来 —— 谜底就在发音上 🎤",
                 font=(FONT, 11), fg=c["sub"], bg=c["bg"]).pack(anchor="w", pady=(4, 0))
        self.theme_btn = ttk.Button(head, text="🌗 深色" if self.theme_name == "light" else "☀️ 浅色",
                                    command=self._toggle_theme, style="Ghost.TButton")
        self.theme_btn.pack(side="right", anchor="n")

    def _toggle_theme(self):
        saved = ""
        try:
            saved = self.inp.get("1.0", "end").strip()
        except AttributeError:
            pass
        self.theme_name = "dark" if self.theme_name == "light" else "light"
        logger.info(f"切换主题：{self.theme_name}")
        store.set_theme(self.theme_name)
        self.c = theme.colors(self.theme_name)
        self._setup_style()
        self.head.destroy()
        self._build_header()
        self.mode_bar.destroy()
        self._build_mode_bar()
        self.input_frame.destroy()
        self._build_shared_input()
        for w in self.container.winfo_children():
            w.destroy()
        self.pages = {}
        self._build_all_pages()
        self._switch_mode(self.mode)
        if saved:
            self.inp.insert("1.0", saved)

    # ---------- 模式切换 ----------
    def _build_mode_bar(self):
        c = self.c
        bar = tk.Frame(self, bg=c["bg"])
        bar.pack(fill="x", padx=24, pady=(0, 6))
        self.mode_bar = bar
        self.mode_btns = {}
        for mode, label in MODES:
            b = ttk.Button(bar, text=label, style="Ghost.TButton",
                            command=lambda m=mode: self._switch_mode(m))
            b.pack(side="left", padx=(0, 8))
            self.mode_btns[mode] = b

    def _build_shared_input(self):
        c = self.c
        frame = tk.Frame(self, bg=c["bg"])
        self.input_frame = frame
        tk.Label(frame, text="输入中文", font=(FONT, 11, "bold"), bg=c["bg"], fg=c["ink"]).pack(anchor="w", padx=4)
        self.inp = tk.Text(frame, height=4, font=(FONT, 15), wrap="word", relief="solid",
                           borderwidth=1, bg=c["input"], fg=c["ink"], padx=12, pady=10)
        self.inp.pack(fill="x", padx=4, pady=(4, 0))
        self.inp.bind("<Control-Return>", lambda e: self._primary_action())

    def _build_all_pages(self):
        self._build_banjiang_page()
        self._build_normal_page()
        self._build_vocab_page()
        self._build_quiz_page()
        self._build_record_page()
        self._build_db_page()
        self._build_achv_page()

    def _switch_mode(self, mode: str):
        self.mode = mode
        # 只显示当前页：先全部撤销布局，再铺当前页，避免多页叠放穿透
        for p in self.pages.values():
            p.place_forget()
        page = self.pages[mode]
        page.place(relx=0, rely=0, relwidth=1, relheight=1)
        page.tkraise()
        if mode in ("banjiang", "normal"):
            # before=container：保证输入框始终排在内容区之前，不被挤到底部
            self.input_frame.pack(fill="x", padx=24, pady=(0, 6), before=self.container)
        else:
            self.input_frame.pack_forget()
        if mode == "record":
            self._record_refresh()
        if mode == "achv":
            self._build_achv_page()

    def _primary_action(self):
        if self.mode == "banjiang":
            self.do_convert()
        elif self.mode == "normal":
            self._tr_translate()

    # ---------- 通用辅助 ----------
    def _toast(self, msg: str):
        self.status.config(text=msg)

    def _copy_text(self, text: str):
        if not text:
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        self._toast("已复制到剪贴板 ✔")

    # ================= 散装转换 =================
    def _build_banjiang_page(self):
        c = self.c
        page = tk.Frame(self.container, bg=c["bg"])
        self.pages["banjiang"] = page

        tag = tk.Frame(page, bg=c["soft"])
        tag.pack(fill="x", padx=4, pady=(0, 8))
        tk.Label(tag, text="🎤 接力英语猜词 · 名场面复刻：把中文按读音拼成一串散装英文，谜底就在发音上",
                 bg=c["soft"], fg=c["sub"], font=(FONT, 10)).pack(anchor="w", padx=14, pady=8)

        bar = tk.Frame(page, bg=c["bg"])
        bar.pack(fill="x", padx=4, pady=10)
        ttk.Button(bar, text="翻译（散装版）", command=self.do_convert, style="Primary.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(bar, text="🔀 换一批", command=self.do_reshuffle, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(bar, text="🎲 每日一句", command=self.daily_one, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(bar, text="⭐ 收藏", command=self.favorite_current, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(bar, text="📋 复制", command=self.copy_current, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(bar, text="🖼️ 导出梗图", command=self.export_card, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(bar, text="🧩 九宫格", command=self.export_grid, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(bar, text="✍️ 分享文案", command=self.share_copy, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(bar, text="🔊 读英文", command=lambda: tts.speak(self.current_en, "en")).pack(side="right", padx=4)
        ttk.Button(bar, text="🔊 读中文", command=lambda: tts.speak(self.current_zh, "zh")).pack(side="right", padx=4)

        tk.Label(page, text="散装英文输出", font=(FONT, 11, "bold"), bg=c["bg"], fg=c["sub"]).pack(anchor="w", padx=4)
        self.out_en = tk.Label(page, text="输入中文后点击「翻译」", font=(FONT, 23, "bold"),
                               fg=c["ink"], bg=c["card"], wraplength=940, justify="left", padx=18, pady=16)
        self.out_en.pack(fill="x", padx=4, pady=(4, 10))

        cols = ("zh", "py", "en", "mark")
        self.tree = ttk.Treeview(page, columns=cols, show="headings", height=7)
        self.tree.heading("zh", text="中文")
        self.tree.heading("py", text="拼音")
        self.tree.heading("en", text="散装英文")
        self.tree.heading("mark", text="标注")
        self.tree.column("zh", width=200, anchor="center")
        self.tree.column("py", width=180, anchor="center")
        self.tree.column("en", width=240, anchor="center")
        self.tree.column("mark", width=140, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=4)
        self.tree.bind("<Double-1>", self._on_row_double)

        self.batch_frame = tk.Frame(page, bg=c["bg"])
        self.batch_tree = ttk.Treeview(self.batch_frame, columns=("line", "en"), show="headings", height=4)
        self.batch_tree.heading("line", text="原文行")
        self.batch_tree.heading("en", text="散装英文")
        self.batch_tree.column("line", width=360, anchor="center")
        self.batch_tree.column("en", width=420, anchor="center")
        self.batch_tree.pack(fill="both", expand=True)
        self.batch_tree.bind("<Double-1>", self._batch_reload)

        poly = tk.Frame(page, bg=c["bg"])
        poly.pack(fill="x", padx=4, pady=8)
        tk.Label(poly, text="多音字读音：", bg=c["bg"], fg=c["sub"], font=(FONT, 10)).pack(side="left")
        self.poly_var = tk.StringVar()
        self.poly_box = ttk.Combobox(poly, textvariable=self.poly_var, width=14, state="readonly")
        self.poly_box.pack(side="left", padx=6)
        self.poly_box.bind("<<ComboboxSelected>>", self._apply_poly)
        self.poly_char = ""

        self.status = tk.Label(page, text="", font=(FONT, 10), fg=c["sub"], bg=c["bg"])
        self.status.pack(anchor="w", padx=4, pady=(4, 0))

        back = tk.Frame(page, bg=c["bg"])
        back.pack(fill="x", padx=4, pady=(8, 0))
        tk.Label(back, text="🔁 英文回译：", bg=c["bg"], fg=c["sub"], font=(FONT, 10)).pack(side="left")
        self.back_in = tk.Entry(back, font=(FONT, 13), relief="solid", borderwidth=1, bg=c["input"], fg=c["ink"])
        self.back_in.pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(back, text="反推", command=self.do_backtranslate, style="Ghost.TButton").pack(side="left")
        ttk.Button(back, text="📋 复制推测", command=self._back_copy, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(back, text="🔊 读推测", command=self._back_speak, style="Ghost.TButton").pack(side="left", padx=4)

        self.back_detail = ttk.Treeview(page, columns=("en", "guess"), show="headings", height=3)
        self.back_detail.heading("en", text="散装英文词")
        self.back_detail.heading("guess", text="反推中文 / 拼音")
        self.back_detail.column("en", width=300, anchor="center")
        self.back_detail.column("guess", width=300, anchor="center")
        self.back_detail.pack(fill="x", padx=4, pady=(6, 0))

    def do_convert(self):
        text = self.inp.get("1.0", "end").strip()
        if not text:
            return
        self.current_normal = ""  # 散装转换不带入上一次的标准译文，避免分享串味
        converter.clear_overrides()  # 上次手动选的读音不残留到新句子
        lines = converter.convert_lines(text)
        self.last_lines = lines
        first = lines[0]
        self.blocks = first["blocks"]
        self.current_zh = first["line"]
        self.current_en = first["en"]
        self._render(first["rows"])
        self._render_batch(lines)
        self._fill_poly(first["rows"])
        weak = sum(l["weak_count"] for l in lines)
        if len(lines) > 1:
            msg = f"共 {len(lines)} 行 · 首行 {len(first['rows'])} 个汉字/词"
        else:
            msg = f"共 {len(first['rows'])} 个汉字/词"
        if weak:
            msg += f" · {weak} 处为兜底谐音（标⚠）"
        self._toast(msg)
        logger.info(f"散装转换：{len(lines)} 行 · 弱匹配 {weak} 处 · 输入 {len(text)} 字")
        store.add_history(text, first["en"], kind="banjiang", normal=self.current_normal or "")
        store.incr_convert()

    def _render_batch(self, lines):
        for i in self.batch_tree.get_children():
            self.batch_tree.delete(i)
        if len(lines) <= 1:
            self.batch_frame.pack_forget()
            return
        self.batch_frame.pack(fill="x", padx=4, pady=(6, 0))
        for l in lines[1:]:
            self.batch_tree.insert("", "end", values=(l["line"], l["en"]))

    def _fill_poly(self, rows):
        self.poly_char = ""
        self.poly_box.set("")
        self.poly_box["values"] = []
        for r in rows:
            opts = r.get("options") or []
            if len(opts) > 1:
                self.poly_char = r["zh"]
                self.poly_box["values"] = opts
                self.poly_var.set(r["py"].split()[0] if r["py"] else opts[0])
                break

    def _batch_reload(self, _event=None):
        sel = self.batch_tree.selection()
        if not sel:
            return
        vals = self.batch_tree.item(sel[0], "values")
        self.inp.delete("1.0", "end")
        self.inp.insert("1.0", vals[0])
        self.do_convert()

    def _render(self, rows):
        self.out_en.config(text=self.current_en)
        for i in self.tree.get_children():
            self.tree.delete(i)
        for r in rows:
            mark = "⚠ 抽象" if r["weak"] else ""
            self.tree.insert("", "end", values=(r["zh"], r["py"], r["en"], mark))

    def do_reshuffle(self):
        if not self.blocks:
            return
        converter.reshuffle(self.blocks)
        en_words, rows = [], []
        for b in self.blocks:
            if b["kind"] == "raw":
                en_words.append(b["text"]); continue
            w = b["cands"][b["idx"]] if b["cands"] else "uh"
            en_words.append(w)
            rows.append({"zh": b["text"], "py": " ".join(b["pys"]) or "—", "en": w, "weak": b.get("weak", False)})
        sentence = re.sub(r"\s+([，。！？、,.!?;:])", r"\1", " ".join(en_words)).strip()
        if sentence:
            sentence = sentence[0].upper() + sentence[1:]
        self.current_en = sentence
        self._render(rows)

    def copy_current(self):
        self._copy_text(self.current_en)

    def favorite_current(self):
        if not self.current_en:
            messagebox.showinfo("提示", "请先转换出散装英文")
            return
        note = simpledialog.askstring("收藏备注", "给这些句子加个备注（可留空）：", parent=self)
        if note is None:
            return
        note = note or ""
        if len(self.last_lines) > 1:
            for l in self.last_lines:
                store.add_favorite(l["line"], l["en"], note,
                                   normal=self.current_normal or "", kind="banjiang")
            logger.info(f"收藏散装：批量 {len(self.last_lines)} 句")
            self._toast(f"已收藏 {len(self.last_lines)} 句到梗本 ⭐")
        else:
            store.add_favorite(self.current_zh, self.current_en, note,
                               normal=self.current_normal or "", kind="banjiang")
            logger.info(f"收藏散装：{self.current_zh[:20]}")
            self._toast("已收藏到梗本 ⭐")

    def share_copy(self):
        if not self.current_en:
            messagebox.showinfo("提示", "请先转换出散装英文")
            return
        parts = [f"【中文】{self.current_zh}", f"【散装英文】{self.current_en}"]
        if self.current_normal:
            parts.append(f"【标准译文】{self.current_normal}")
        parts.append("#现在就出发 #散装英语 #翻译界天才")
        self._copy_text("\n".join(parts))

    def daily_one(self):
        zh, en = daily.daily()
        self.inp.delete("1.0", "end")
        self.inp.insert("1.0", zh)
        self.do_convert()
        tts.speak(en, "en")

    def _on_row_double(self, _event):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0], "values")
        if vals and vals[2]:
            tts.speak(vals[2], "en")

    def _apply_poly(self, _event=None):
        if not self.poly_char:
            return
        choice = self.poly_var.get()
        if choice:
            converter.set_override(self.poly_char, choice)
            self.do_convert()

    PALETTE_NAMES = list(card.PALETTES.keys())
    LAYOUT_LABELS = {"center": "居中", "left": "左对齐"}

    def _sticker_files(self):
        d = _stickers_dir()
        if not os.path.isdir(d):
            return []
        return sorted(f for f in os.listdir(d) if f.lower().endswith(".png"))

    def _export_options(self):
        """导出前综合选项：配色 / 排版 / 贴纸。返回 dict 或 None（取消）。"""
        win = tk.Toplevel(self)
        win.title("导出选项")
        win.configure(bg=self.c["bg"])
        win.transient(self)
        win.grab_set()
        win.resizable(False, False)

        row = 0

        def _label(text):
            nonlocal row
            tk.Label(win, text=text, bg=self.c["bg"], fg=self.c["sub"],
                     font=(FONT, 11)).grid(row=row, column=0, sticky="w", padx=16, pady=(14, 4))
            row += 1

        _label("配色模板")
        pal_var = tk.StringVar(value=self.PALETTE_NAMES[0])
        ttk.Combobox(win, textvariable=pal_var, values=self.PALETTE_NAMES,
                     state="readonly", width=20).grid(row=row - 1, column=1, padx=16, pady=4)

        _label("排版")
        lay_var = tk.StringVar(value=self.LAYOUT_LABELS["center"])
        ttk.Combobox(win, textvariable=lay_var, values=list(self.LAYOUT_LABELS.values()),
                     state="readonly", width=20).grid(row=row - 1, column=1, padx=16, pady=4)

        _label("贴纸（可选）")
        stickers = ["无"] + self._sticker_files()
        stick_var = tk.StringVar(value="无")
        ttk.Combobox(win, textvariable=stick_var, values=stickers,
                     state="readonly", width=20).grid(row=row - 1, column=1, padx=16, pady=4)

        result = {"ok": False}

        def on_ok():
            result["ok"] = True
            win.destroy()

        def on_cancel():
            win.destroy()

        btns = tk.Frame(win, bg=self.c["bg"])
        btns.grid(row=row, column=0, columnspan=2, pady=16)
        ttk.Button(btns, text="确定", command=on_ok, style="Primary.TButton").pack(side="left", padx=8)
        ttk.Button(btns, text="取消", command=on_cancel, style="Ghost.TButton").pack(side="left", padx=8)

        self.wait_window(win)
        if not result["ok"]:
            return None
        layout = "left" if lay_var.get() == self.LAYOUT_LABELS["left"] else "center"
        sticker = None
        if stick_var.get() != "无":
            p = os.path.join(_stickers_dir(), stick_var.get())
            sticker = p if os.path.exists(p) else None
        return {"palette": pal_var.get(), "layout": layout, "sticker": sticker}

    def export_card(self):
        if not self.current_en:
            messagebox.showinfo("提示", "请先转换出散装英文再导出梗图")
            return
        opts = self._export_options()
        if opts is None:
            return
        multi = len(self.last_lines) > 1
        if multi:
            out_dir = filedialog.askdirectory(title="选择图集保存文件夹")
            if not out_dir:
                return
            items = [{"zh": l["line"], "en": l["en"]} for l in self.last_lines]
            try:
                paths = card.make_cards(items, out_dir, palette=opts["palette"],
                                        layout=opts["layout"], sticker=opts["sticker"])
                messagebox.showinfo("完成", f"已导出 {len(paths)} 张梗图：\n{out_dir}")
            except Exception as e:
                logger.exception(e, "批量导出梗图失败")
                messagebox.showerror("导出失败", str(e))
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png", initialfile="散装英语梗图.png",
            filetypes=[("PNG 图片", "*.png")])
        if not path:
            return
        try:
            card.make_card(self.current_zh, self.current_en, path, palette=opts["palette"],
                           layout=opts["layout"], sticker=opts["sticker"])
            messagebox.showinfo("完成", f"梗图已保存到：\n{path}")
        except Exception as e:
            logger.exception(e, "导出梗图失败")
            messagebox.showerror("导出失败", str(e))

    def do_backtranslate(self):
        text = self.back_in.get().strip()
        if not text:
            return
        b = backtranslate.translate_back(text)
        self.last_back = b
        for i in self.back_detail.get_children():
            self.back_detail.delete(i)
        for d in b["detail"]:
            self.back_detail.insert("", "end", values=(d["en"], d["guess"]))
        self._toast(f"反推推测：{b['guess']}（仅供娱乐）")

    def _back_copy(self):
        b = getattr(self, "last_back", None)
        if b:
            self._copy_text(b["guess"])

    def _back_speak(self):
        b = getattr(self, "last_back", None)
        if b:
            tts.speak(b["guess"], "zh")

    def export_grid(self):
        lines = self.last_lines
        if len(lines) < 2:
            messagebox.showinfo("提示", "九宫格需要至少两条句子，可先粘贴多行批量转换")
            return
        opts = self._export_options()
        if opts is None:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png", initialfile="散装英语九宫格.png",
            filetypes=[("PNG 图片", "*.png")])
        if not path:
            return
        items = [{"zh": l["line"], "en": l["en"]} for l in lines]
        try:
            card.make_grid(items, path, palette=opts["palette"],
                           layout=opts["layout"], sticker=opts["sticker"])
            messagebox.showinfo("完成", f"九宫格已保存：\n{path}")
        except Exception as e:
            logger.exception(e, "导出九宫格失败")
            messagebox.showerror("导出失败", str(e))

    # ================= 正常翻译 =================
    def _build_normal_page(self):
        c = self.c
        page = tk.Frame(self.container, bg=c["bg"])
        self.pages["normal"] = page

        bar = tk.Frame(page, bg=c["bg"])
        bar.pack(fill="x", padx=4, pady=10)
        ttk.Button(bar, text="翻译（标准英文）", command=self._tr_translate, style="Primary.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(bar, text="🔊 读英文", command=self._tr_speak, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(bar, text="⭐ 收藏译文", command=self._tr_favorite, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(bar, text="📋 复制译文", command=self._tr_copy, style="Ghost.TButton").pack(side="left", padx=4)

        self.tr_out = tk.Label(page, text="输入中文，得到标准英文译文", font=(FONT, 18, "bold"),
                               fg=c["ink"], bg=c["card"], wraplength=940, justify="left", padx=18, pady=16)
        self.tr_out.pack(fill="x", padx=4, pady=(6, 4))
        self.tr_src = tk.Label(page, text="", font=(FONT, 9), fg=c["sub"], bg=c["bg"])
        self.tr_src.pack(anchor="w", padx=4)

        tip = tk.Frame(page, bg=c["soft"])
        tip.pack(fill="x", padx=4, pady=(16, 0))
        tk.Label(tip, text="💡 正常翻译给的是完整、规范的英文句子；散装转换只按读音凑词，两者用途不同。",
                 font=(FONT, 10), fg=c["sub"], bg=c["soft"], wraplength=940, justify="left").pack(anchor="w", padx=14, pady=12)

    def _tr_translate(self):
        zh = self.inp.get("1.0", "end").strip()
        if not zh:
            return
        self.tr_out.config(text="翻译中…")
        self.update()
        res = translate.translate_normal(zh)
        en = res["en"]
        if not en:
            self.tr_out.config(text="（暂未译出，请检查网络或换个说法）")
            self.tr_src.config(text="来源：失败")
            self.current_normal = ""
            return
        en = en.rstrip(" ,.。")
        en = en[0].upper() + en[1:] if en else en
        self.current_normal = en
        self.tr_out.config(text=en)
        src = {"online": "来源：在线翻译", "offline": "来源：离线常用词典", "fail": "来源：失败"}[res["source"]]
        self.tr_src.config(text=src)
        logger.info(f"正常翻译：{res['source']} · {zh[:20]} → {en[:30]}")
        store.add_history(zh, en, kind="normal", normal=en)

    def _tr_speak(self):
        tts.speak(self.tr_out.cget("text"), "en")

    def _tr_favorite(self):
        zh = self.inp.get("1.0", "end").strip()
        if not self.current_normal:
            messagebox.showinfo("提示", "请先译出标准英文")
            return
        note = simpledialog.askstring("收藏备注", "给这句译文加个备注（可留空）：", parent=self)
        if note is None:
            return
        store.add_favorite(zh, self.current_normal, note or "", normal=self.current_normal, kind="normal")
        logger.info(f"收藏译文：{zh[:20]}")
        self._toast("译文已收藏 ⭐")

    def _tr_copy(self):
        self._copy_text(self.current_normal)

    # ================= 背词学习 =================
    def _build_vocab_page(self):
        c = self.c
        page = tk.Frame(self.container, bg=c["bg"])
        self.pages["vocab"] = page

        # 顶部：单元选择 + 报告概览
        top = tk.Frame(page, bg=c["bg"])
        top.pack(fill="x", padx=4, pady=(4, 8))
        tk.Label(top, text="主题单元：", bg=c["bg"], fg=c["sub"], font=(FONT, 11)).pack(side="left")
        self._unit_to_key = {v: k for k, v in vocab.UNITS.items()}
        self._unit_to_key["全部"] = "all"
        self.unit_var = tk.StringVar(value="全部")
        unit_box = ttk.Combobox(top, textvariable=self.unit_var, width=14, state="readonly",
                                values=["全部"] + list(vocab.UNITS.values()))
        unit_box.pack(side="left", padx=6)
        unit_box.bind("<<ComboboxSelected>>", lambda e: self._vocab_change_unit())

        self.report_lbl = tk.Label(top, text="", bg=c["bg"], fg=c["brand"], font=(FONT, 11, "bold"))
        self.report_lbl.pack(side="right")

        # 词卡
        self.card_box = tk.Frame(page, bg=c["card"], relief="solid", borderwidth=1)
        self.card_box.pack(fill="x", padx=4)
        self.c_word = tk.Label(self.card_box, font=(FONT, 26, "bold"), fg=c["brand"], bg=c["card"])
        self.c_word.pack(pady=(18, 2))
        self.c_phon = tk.Label(self.card_box, font=(FONT, 13), fg=c["sub"], bg=c["card"])
        self.c_phon.pack()
        self.c_pos = tk.Label(self.card_box, font=(FONT, 11), fg=c["sub"], bg=c["card"])
        self.c_pos.pack()
        self.c_mean = tk.Label(self.card_box, font=(FONT, 15), fg=c["ink"], bg=c["card"], wraplength=900)
        self.c_mean.pack(pady=(10, 4))
        self.c_ex = tk.Label(self.card_box, font=(FONT, 11), fg=c["sub"], bg=c["card"], wraplength=900)
        self.c_ex.pack(pady=(0, 2))
        self.c_hint = tk.Label(self.card_box, font=(FONT, 10), fg=c["brand"], bg=c["card"])
        self.c_hint.pack(pady=(2, 10))
        self.c_status = tk.Label(self.card_box, font=(FONT, 10), fg=c["sub"], bg=c["card"])
        self.c_status.pack(pady=(0, 14))

        nav = tk.Frame(page, bg=c["bg"])
        nav.pack(fill="x", padx=4, pady=8)
        ttk.Button(nav, text="← 上一词", command=self._vocab_prev, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(nav, text="下一词 →", command=self._vocab_next, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(nav, text="🔊 读单词", command=self._vocab_speak, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(nav, text="✅ 认识", command=lambda: self._vocab_mark(True), style="Primary.TButton").pack(side="right", padx=4)
        ttk.Button(nav, text="🔁 再背", command=lambda: self._vocab_mark(False), style="Ghost.TButton").pack(side="right", padx=4)

        # 测验区
        tk.Label(page, text="词汇测验", font=(FONT, 11, "bold"), bg=c["bg"], fg=c["ink"]).pack(anchor="w", padx=4, pady=(10, 6))
        qbar = tk.Frame(page, bg=c["bg"])
        qbar.pack(fill="x", padx=4)
        self.vq_type_var = tk.StringVar(value="choice")
        ttk.Radiobutton(qbar, text="选释义", variable=self.vq_type_var, value="choice",
                        command=self._vq_next).pack(side="left", padx=(0, 14))
        ttk.Radiobutton(qbar, text="听音辨词", variable=self.vq_type_var, value="listen",
                        command=self._vq_next).pack(side="left", padx=(0, 14))
        ttk.Radiobutton(qbar, text="拼写单词", variable=self.vq_type_var, value="spell",
                        command=self._vq_next).pack(side="left")

        self.vq_prompt = tk.Label(page, font=(FONT, 15, "bold"), fg=c["ink"], bg=c["card"],
                                  wraplength=940, justify="center", padx=18, pady=14)
        self.vq_prompt.pack(fill="x", padx=4, pady=(6, 6))

        self.vq_opt_bar = tk.Frame(page, bg=c["bg"])
        self.vq_opt_bar.pack(fill="x", padx=4)
        self.vq_btns = []
        for i in range(4):
            b = ttk.Button(self.vq_opt_bar, text="", style="Ghost.TButton",
                           command=lambda idx=i: self._vq_judge_choice(idx))
            b.pack(side="left", expand=True, fill="x", padx=4, pady=4)
            self.vq_btns.append(b)

        self.vq_spell_bar = tk.Frame(page, bg=c["bg"])
        self.vq_spell_entry = tk.Entry(self.vq_spell_bar, font=(FONT, 15), relief="solid",
                                       borderwidth=1, bg=c["input"], fg=c["ink"])
        self.vq_spell_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.vq_spell_entry.bind("<Return>", lambda e: self._vq_judge_spell())
        ttk.Button(self.vq_spell_bar, text="提交拼写", command=self._vq_judge_spell, style="Primary.TButton").pack(side="left")

        self.vq_result = tk.Label(page, text="", font=(FONT, 12), fg=c["sub"], bg=c["bg"])
        self.vq_result.pack(pady=4)
        self.vq_score = tk.Label(page, text="本轮 0/0", font=(FONT, 11), fg=c["brand"], bg=c["bg"])
        self.vq_score.pack()

        # 生词本 + 报告
        bottom = tk.Frame(page, bg=c["bg"])
        bottom.pack(fill="both", expand=True, padx=4, pady=(12, 0))
        left = tk.Frame(bottom, bg=c["bg"])
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(left, text="📕 生词本（弱词 / 待复习）", font=(FONT, 11, "bold"), bg=c["bg"], fg=c["ink"]).pack(anchor="w")
        self.wrong_tree = ttk.Treeview(left, columns=("word", "status"), show="headings", height=6)
        self.wrong_tree.heading("word", text="单词")
        self.wrong_tree.heading("status", text="状态")
        self.wrong_tree.column("word", width=220, anchor="center")
        self.wrong_tree.column("status", width=160, anchor="center")
        self.wrong_tree.pack(fill="both", expand=True, pady=(6, 0))
        wbar = tk.Frame(left, bg=c["bg"])
        wbar.pack(fill="x", pady=6)
        ttk.Button(wbar, text="🗑 移出生词本", command=self._wrong_remove, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(wbar, text="🧹 清空生词本", command=self._wrong_clear, style="Ghost.TButton").pack(side="left", padx=4)

        right = tk.Frame(bottom, bg=c["bg"])
        right.pack(side="right", fill="both", expand=True)
        tk.Label(right, text="📊 学习报告", font=(FONT, 11, "bold"), bg=c["bg"], fg=c["ink"]).pack(anchor="w")
        self.report_box = tk.Frame(right, bg=c["card"], relief="solid", borderwidth=1)
        self.report_box.pack(fill="both", expand=True, pady=(6, 0))
        self.report_body = tk.Label(self.report_box, text="", font=(FONT, 11), fg=c["ink"],
                                   bg=c["card"], justify="left", wraplength=360)
        self.report_body.pack(anchor="w", padx=16, pady=14)
        gbar = tk.Frame(right, bg=c["bg"])
        gbar.pack(fill="x", pady=6)
        tk.Label(gbar, text="每日目标：", bg=c["bg"], fg=c["sub"], font=(FONT, 10)).pack(side="left")
        self.goal_entry = tk.Entry(gbar, width=6, font=(FONT, 11), relief="solid", borderwidth=1,
                                   bg=c["input"], fg=c["ink"])
        self.goal_entry.pack(side="left", padx=4)
        ttk.Button(gbar, text="保存目标", command=self._goal_save, style="Ghost.TButton").pack(side="left", padx=4)

        self._vocab_change_unit()
        self._refresh_report()
        self._wrong_refresh()
        self._vq_next()

    # 词卡浏览
    def _vocab_change_unit(self):
        label = self.unit_var.get()
        self.vocab_unit = self._unit_to_key.get(label, "all")
        self.vocab_words = vocab.words_by_unit(self.vocab_unit)
        self.vocab_idx = 0
        self._vocab_show()

    def _vocab_show(self):
        if not self.vocab_words:
            return
        w = self.vocab_words[self.vocab_idx % len(self.vocab_words)]
        self.c_word.config(text=w["word"])
        self.c_phon.config(text=w["phonetic"])
        self.c_pos.config(text=w["pos"])
        self.c_mean.config(text="释义：" + w["meaning"])
        self.c_ex.config(text="例句：" + w["example"])
        self.c_hint.config(text="谐音助记：" + w["hint"])
        card = store.get_card(w["word"])
        self.c_status.config(text="掌握度：" + srs.status_text(card))

    def _vocab_prev(self):
        self.vocab_idx = (self.vocab_idx - 1) % len(self.vocab_words)
        self._vocab_show()

    def _vocab_next(self):
        self.vocab_idx = (self.vocab_idx + 1) % len(self.vocab_words)
        self._vocab_show()

    def _vocab_speak(self):
        tts.speak(self.c_word.cget("text"), "en")

    def _vocab_mark(self, known: bool):
        w = self.vocab_words[self.vocab_idx % len(self.vocab_words)]
        srs.review(w["word"], known)
        logger.info(f"背词标记：{w['word']} · {'认识' if known else '再背'}")
        store.mark_study("new" if not store.get_card(w["word"]) else "review")
        self._vocab_show()
        self._refresh_report()
        self._wrong_refresh()
        self._toast("已记住，继续保持 💪" if known else "已加入生词本，稍后回炉 🔁")
        self._vocab_next()

    # 词汇测验
    def _vq_next(self):
        self.vq_type = self.vq_type_var.get()
        self.vq_current = vocab.random_word(self.vocab_unit)
        _, self.vq_options = vocab.quiz_options(self.vq_current)
        self.vq_result.config(text="")
        if self.vq_type == "spell":
            self.vq_opt_bar.pack_forget()
            self.vq_spell_bar.pack(fill="x", padx=4, pady=(0, 4))
            self.vq_prompt.config(text=f"「{self.vq_current['meaning']}」拼出对应的英文单词")
            self.vq_spell_entry.delete(0, "end")
        else:
            self.vq_spell_bar.pack_forget()
            self.vq_opt_bar.pack(fill="x", padx=4)
            for b, opt in zip(self.vq_btns, self.vq_options):
                b.config(text=opt)
            if self.vq_type == "listen":
                self.vq_prompt.config(text="🔊 听发音，选出听到的单词")
                self.after(300, lambda: tts.speak(self.vq_current["word"], "en"))
            else:
                self.vq_prompt.config(text=f"「{self.vq_current['meaning']}」对应的英文是？")

    def _vq_record(self, ok: bool):
        store.record_vocab(ok, self.vq_current["word"])
        logger.info(f"词汇测验：{self.vq_current['word']} · {'对' if ok else '错'}")
        store.mark_study("review")
        self.vq_total += 1
        if ok:
            self.vq_score_n += 1
        self.vq_score.config(text=f"本轮 {self.vq_score_n}/{self.vq_total}")
        self._refresh_report()
        self._wrong_refresh()

    def _vq_judge_choice(self, idx: int):
        if not self.vq_current:
            return
        chosen = self.vq_options[idx]
        ok = vocab.norm(chosen) == vocab.norm(self.vq_current["word"])
        self._vq_record(ok)
        if ok:
            self.vq_result.config(text="✔ 答对了！", fg=self.c["brand"])
        else:
            self.vq_result.config(text=f"✘ 正确答案：{self.vq_current['word']}", fg=self.c["sub"])
        self.after(900, self._vq_next)

    def _vq_judge_spell(self):
        if not self.vq_current:
            return
        ans = self.vq_spell_entry.get().strip()
        if not ans:
            return
        ok = vocab.spell_check(ans, self.vq_current["word"])
        self._vq_record(ok)
        if ok:
            self.vq_result.config(text="✔ 拼写正确！", fg=self.c["brand"])
        else:
            self.vq_result.config(text=f"✘ 正确拼写：{self.vq_current['word']}", fg=self.c["sub"])
        self.after(900, self._vq_next)

    # 生词本 / 报告
    def _wrong_refresh(self):
        for i in self.wrong_tree.get_children():
            self.wrong_tree.delete(i)
        for word in store.load()["vocab_wrong"]:
            card = store.get_card(word)
            self.wrong_tree.insert("", "end", values=(word, srs.status_text(card)))

    def _wrong_remove(self):
        sel = self.wrong_tree.selection()
        if not sel:
            return
        word = self.wrong_tree.item(sel[0], "values")[0]
        store.remove_vocab_wrong(word)
        self._wrong_refresh()

    def _wrong_clear(self):
        if messagebox.askyesno("清空生词本", "确定清空全部词汇生词本？"):
            store.clear_vocab_wrong()
            self._wrong_refresh()

    def _refresh_report(self):
        r = store.study_report()
        self.report_lbl.config(text=f"今日 {r['today']} · 连续打卡 {r['streak']} 天")
        lines = [
            f"今日学习：{r['today']} 词（新学 {r['today_new']} · 复习 {r['today_review']}）",
            f"累计测验：{r['v_total']} 题 · 答对率 {r['accuracy']}%",
            f"连续打卡：{r['streak']} 天",
            f"已掌握：{r['known']} 词 · 生词本 {r['wrong']} 词",
            f"每日目标：{r['today']}/{r['goal']} 词",
        ]
        self.report_body.config(text="\n".join(lines))

    def _goal_save(self):
        try:
            n = int(self.goal_entry.get().strip())
            store.set_daily_goal(n)
            self._refresh_report()
            self._toast("每日目标已保存 ✔")
        except ValueError:
            messagebox.showinfo("提示", "请输入数字")

    # ================= 猜词挑战 =================
    def _build_quiz_page(self):
        c = self.c
        page = tk.Frame(self.container, bg=c["bg"])
        self.pages["quiz"] = page

        mode_bar = tk.Frame(page, bg=c["bg"])
        mode_bar.pack(fill="x", padx=4, pady=(14, 10))
        self.quiz_mode = tk.StringVar(value="zh2en")
        ttk.Radiobutton(mode_bar, text="中文 → 猜散装英文", variable=self.quiz_mode,
                        value="zh2en", command=self._restart_quiz).pack(side="left", padx=(0, 16))
        ttk.Radiobutton(mode_bar, text="散装英文 → 猜中文", variable=self.quiz_mode,
                        value="en2zh", command=self._restart_quiz).pack(side="left")
        self.wrong_only = tk.BooleanVar(value=False)
        ttk.Checkbutton(mode_bar, text="只练错题", variable=self.wrong_only,
                        command=self._restart_quiz).pack(side="left", padx=16)

        self.q_prompt = tk.Label(page, text="点击「开始」出题", font=(FONT, 20, "bold"),
                                 fg=c["ink"], bg=c["card"], wraplength=940, justify="center", padx=18, pady=28)
        self.q_prompt.pack(fill="x", padx=4, pady=(10, 12))

        ans_bar = tk.Frame(page, bg=c["bg"])
        ans_bar.pack(fill="x", padx=4)
        self.q_ans = tk.Entry(ans_bar, font=(FONT, 16), relief="solid", borderwidth=1, bg=c["input"], fg=c["ink"])
        self.q_ans.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.q_ans.bind("<Return>", lambda e: self._judge())

        btn_bar = tk.Frame(page, bg=c["bg"])
        btn_bar.pack(fill="x", padx=4, pady=12)
        ttk.Button(btn_bar, text="提交", command=self._judge, style="Primary.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(btn_bar, text="下一题", command=self._next, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(btn_bar, text="重新开始", command=self._restart_quiz, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(btn_bar, text="清空错题本", command=self._clear_wrong, style="Ghost.TButton").pack(side="right")

        self.q_result = tk.Label(page, text="", font=(FONT, 13), fg=c["sub"], bg=c["bg"], justify="center")
        self.q_result.pack(pady=10)
        self.q_score = tk.Label(page, text="", font=(FONT, 12), fg=c["brand"], bg=c["bg"])
        self.q_score.pack()

        self._restart_quiz()

    def _restart_quiz(self):
        self.quiz = Quiz(self.quiz_mode.get(), wrong_only=self.wrong_only.get())
        self.q_result.config(text="")
        self._next()

    def _next(self):
        q = self.quiz.next_question()
        if q is None:
            self.q_prompt.config(text="本轮结束！")
            self.q_result.config(text=self.quiz.summary())
            return
        self.q_prompt.config(text=q)
        self.q_ans.delete(0, "end")
        self.q_ans.focus_set()
        self.q_result.config(text="")

    def _judge(self):
        if not self.quiz or self.quiz.current is None:
            return
        ans = self.q_ans.get().strip()
        if not ans:
            return
        ok, correct = self.quiz.judge(ans)
        logger.info(f"猜词挑战：{'对' if ok else '错'} · 正确答案 {correct}")
        if ok:
            self.q_result.config(text="✔ 答对了！", fg=self.c["brand"])
        else:
            self.q_result.config(text=f"✘ 正确答案：{correct}", fg=self.c["sub"])
        self.q_score.config(text=self.quiz.summary())

    def _clear_wrong(self):
        store.clear_wrong()
        self._toast("错题本已清空")

    # ================= 记录收藏 =================
    def _build_record_page(self):
        c = self.c
        page = tk.Frame(self.container, bg=c["bg"])
        self.pages["record"] = page

        paned = tk.PanedWindow(page, orient="horizontal", bg=c["bg"])
        paned.pack(fill="both", expand=True, padx=4, pady=4)

        left = tk.Frame(paned, bg=c["bg"])
        paned.add(left, minsize=380)
        tk.Label(left, text="📜 历史记录", font=(FONT, 12, "bold"), bg=c["bg"], fg=c["ink"]).pack(anchor="w", pady=(4, 6))
        hs = tk.Frame(left, bg=c["bg"])
        hs.pack(fill="x")
        tk.Label(hs, text="搜索：", bg=c["bg"], fg=c["sub"], font=(FONT, 10)).pack(side="left")
        self.hist_search = tk.Entry(hs, font=(FONT, 11), relief="solid", borderwidth=1, bg=c["input"], fg=c["ink"])
        self.hist_search.pack(side="left", fill="x", expand=True, padx=6)
        self.hist_search.bind("<KeyRelease>", lambda e: self._record_refresh())
        self.hist_tree = ttk.Treeview(left, columns=("kind", "zh", "en"), show="headings", height=12)
        self.hist_tree.heading("kind", text="类型")
        self.hist_tree.heading("zh", text="中文")
        self.hist_tree.heading("en", text="译文 / 散装")
        self.hist_tree.column("kind", width=90, anchor="center")
        self.hist_tree.column("zh", width=180, anchor="center")
        self.hist_tree.column("en", width=220, anchor="center")
        self.hist_tree.pack(fill="both", expand=True, pady=(6, 0))
        self.hist_tree.bind("<Double-1>", self._hist_reload)
        lb = tk.Frame(left, bg=c["bg"]); lb.pack(fill="x", pady=8)
        ttk.Button(lb, text="重扫选中", command=self._hist_reload, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(lb, text="复制英文", command=self._hist_copy, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(lb, text="清空历史", command=self._hist_clear, style="Ghost.TButton").pack(side="right")

        right = tk.Frame(paned, bg=c["bg"])
        paned.add(right, minsize=380)
        tk.Label(right, text="⭐ 收藏梗本", font=(FONT, 12, "bold"), bg=c["bg"], fg=c["ink"]).pack(anchor="w", pady=(4, 6))
        fs = tk.Frame(right, bg=c["bg"])
        fs.pack(fill="x")
        tk.Label(fs, text="搜索：", bg=c["bg"], fg=c["sub"], font=(FONT, 10)).pack(side="left")
        self.fav_search = tk.Entry(fs, font=(FONT, 11), relief="solid", borderwidth=1, bg=c["input"], fg=c["ink"])
        self.fav_search.pack(side="left", fill="x", expand=True, padx=6)
        self.fav_search.bind("<KeyRelease>", lambda e: self._record_refresh())
        self.fav_tree = ttk.Treeview(right, columns=("kind", "zh", "en", "note"), show="headings", height=12)
        self.fav_tree.heading("kind", text="类型")
        self.fav_tree.heading("zh", text="中文")
        self.fav_tree.heading("en", text="译文 / 散装")
        self.fav_tree.heading("note", text="备注")
        self.fav_tree.column("kind", width=90, anchor="center")
        self.fav_tree.column("zh", width=150, anchor="center")
        self.fav_tree.column("en", width=190, anchor="center")
        self.fav_tree.column("note", width=130, anchor="center")
        self.fav_tree.pack(fill="both", expand=True, pady=(6, 0))
        self.fav_tree.bind("<Double-1>", self._fav_reload)
        fb = tk.Frame(right, bg=c["bg"]); fb.pack(fill="x", pady=8)
        ttk.Button(fb, text="朗读英文", command=self._fav_speak, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(fb, text="🖼️ 导出收藏图集", command=self._fav_export_all, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(fb, text="🧩 收藏九宫格", command=self._fav_grid, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(fb, text="删除收藏", command=self._fav_delete, style="Ghost.TButton").pack(side="right")

        self._record_refresh()

    def _record_refresh(self):
        hkw = self.hist_search.get().strip().lower()
        for i in self.hist_tree.get_children():
            self.hist_tree.delete(i)
        for h in store.load()["history"]:
            kind = "正常" if h.get("kind") == "normal" else "散装"
            blob = f"{h['zh']} {h['en']}"
            if not hkw or hkw in blob.lower():
                self.hist_tree.insert("", "end", values=(kind, h["zh"], h["en"]))
        fkw = self.fav_search.get().strip().lower()
        for i in self.fav_tree.get_children():
            self.fav_tree.delete(i)
        for f in store.load()["favorites"]:
            kind = "正常" if f.get("kind") == "normal" else "散装"
            blob = f"{f['zh']} {f['en']} {f.get('note', '')}"
            if not fkw or fkw in blob.lower():
                self.fav_tree.insert("", "end", values=(kind, f["zh"], f["en"], f.get("note", "")))

    def _selected(self, tree):
        sel = tree.selection()
        if not sel:
            return None
        return tree.item(sel[0], "values")

    def _hist_reload(self, _event=None):
        vals = self._selected(self.hist_tree)
        if not vals:
            return
        self._reload_back(vals[0], vals[1], vals[2] if len(vals) > 2 else "")

    def _fav_reload(self, _event=None):
        vals = self._selected(self.fav_tree)
        if not vals:
            return
        self._reload_back(vals[0], vals[1], vals[2] if len(vals) > 2 else "")

    def _reload_back(self, kind_label: str, zh: str, saved_en: str = ""):
        """按记录类型回填到对应模式：正常译文进正常翻译，散装进散装转换。"""
        self.inp.delete("1.0", "end")
        self.inp.insert("1.0", zh)
        if kind_label == "正常":
            self._switch_mode("normal")
            if saved_en:
                # 直接复用本地已存译文，不重复联网
                self.current_normal = saved_en
                self.tr_out.config(text=saved_en)
                self.tr_src.config(text="来源：本地记录")
            else:
                self._tr_translate()
        else:
            self._switch_mode("banjiang")
            self.do_convert()

    def _hist_copy(self):
        vals = self._selected(self.hist_tree)
        if vals:
            self._copy_text(vals[2])

    def _hist_clear(self):
        if messagebox.askyesno("清空历史", "确定清空全部历史记录？"):
            store.clear_history()
            self._record_refresh()

    def _fav_speak(self):
        vals = self._selected(self.fav_tree)
        if vals:
            tts.speak(vals[2], "en")

    def _fav_delete(self):
        vals = self._selected(self.fav_tree)
        if vals:
            store.remove_favorite(vals[1])
            self._record_refresh()

    def _fav_export_all(self):
        favs = store.load()["favorites"]
        if not favs:
            messagebox.showinfo("提示", "收藏梗本还是空的，先收藏几句吧")
            return
        opts = self._export_options()
        if opts is None:
            return
        out_dir = filedialog.askdirectory(title="选择收藏图集保存文件夹")
        if not out_dir:
            return
        items = [{"zh": f["zh"], "en": f["en"]} for f in favs]
        try:
            paths = card.make_cards(items, out_dir, palette=opts["palette"],
                                    layout=opts["layout"], sticker=opts["sticker"])
            messagebox.showinfo("完成", f"已导出 {len(paths)} 张收藏梗图：\n{out_dir}")
        except Exception as e:
            logger.exception(e, "导出收藏图集失败")
            messagebox.showerror("导出失败", str(e))

    def _fav_grid(self):
        favs = store.load()["favorites"]
        if len(favs) < 2:
            messagebox.showinfo("提示", "收藏至少两句才能拼九宫格")
            return
        opts = self._export_options()
        if opts is None:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png", initialfile="收藏九宫格.png",
            filetypes=[("PNG 图片", "*.png")])
        if not path:
            return
        items = [{"zh": f["zh"], "en": f["en"]} for f in favs]
        try:
            card.make_grid(items, path, palette=opts["palette"],
                           layout=opts["layout"], sticker=opts["sticker"])
            messagebox.showinfo("完成", f"九宫格已保存：\n{path}")
        except Exception as e:
            logger.exception(e, "导出收藏九宫格失败")
            messagebox.showerror("导出失败", str(e))

    # ================= 我的词库 =================
    def _build_db_page(self):
        c = self.c
        page = tk.Frame(self.container, bg=c["bg"])
        self.pages["db"] = page

        tk.Label(page, text="给指定的字 / 词绑定专属英文谐音词，转换时优先套用",
                 font=(FONT, 11), fg=c["sub"], bg=c["bg"]).pack(anchor="w", padx=4, pady=(12, 10))

        form = tk.Frame(page, bg=c["bg"])
        form.pack(fill="x", padx=4, pady=(0, 10))
        tk.Label(form, text="字词", bg=c["bg"], fg=c["ink"]).pack(side="left", padx=(0, 6))
        self.db_word = tk.Entry(form, font=(FONT, 14), width=14, relief="solid", borderwidth=1, bg=c["input"], fg=c["ink"])
        self.db_word.pack(side="left", padx=(0, 16))
        tk.Label(form, text="英文词", bg=c["bg"], fg=c["ink"]).pack(side="left", padx=(0, 6))
        self.db_en = tk.Entry(form, font=(FONT, 14), width=18, relief="solid", borderwidth=1, bg=c["input"], fg=c["ink"])
        self.db_en.pack(side="left", padx=(0, 16))
        ttk.Button(form, text="＋ 添加", command=self._db_add, style="Primary.TButton").pack(side="left")

        search = tk.Frame(page, bg=c["bg"])
        search.pack(fill="x", padx=4, pady=(0, 8))
        tk.Label(search, text="搜索：", bg=c["bg"], fg=c["sub"], font=(FONT, 10)).pack(side="left")
        self.db_search = tk.Entry(search, font=(FONT, 12), relief="solid", borderwidth=1, bg=c["input"], fg=c["ink"])
        self.db_search.pack(side="left", fill="x", expand=True, padx=6)
        self.db_search.bind("<KeyRelease>", lambda e: self._db_refresh())

        cols = ("word", "en")
        self.db_tree = ttk.Treeview(page, columns=cols, show="headings", height=9)
        self.db_tree.heading("word", text="字词")
        self.db_tree.heading("en", text="专属英文词")
        self.db_tree.column("word", width=280, anchor="center")
        self.db_tree.column("en", width=320, anchor="center")
        self.db_tree.pack(fill="both", expand=True, padx=4)

        bar = tk.Frame(page, bg=c["bg"])
        bar.pack(fill="x", padx=4, pady=10)
        ttk.Button(bar, text="🗑 删除选中", command=self._db_delete, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(bar, text="📥 导入 JSON", command=self._db_import, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(bar, text="📤 导出 JSON", command=self._db_export, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(bar, text="📋 批量粘贴", command=self._db_bulk, style="Ghost.TButton").pack(side="left", padx=4)
        ttk.Button(bar, text="📂 打开数据目录", command=self._open_data_dir, style="Ghost.TButton").pack(side="right", padx=4)
        ttk.Button(bar, text="♻️ 还原默认", command=self._db_reset, style="Ghost.TButton").pack(side="right")
        self._db_refresh()

    def _db_all(self):
        return phrase_db.load()

    def _db_refresh(self):
        kw = self.db_search.get().strip().lower()
        for i in self.db_tree.get_children():
            self.db_tree.delete(i)
        for w, en in self._db_all().items():
            if not kw or kw in w.lower() or kw in en.lower():
                self.db_tree.insert("", "end", values=(w, en))

    def _db_add(self):
        w = self.db_word.get().strip()
        en = self.db_en.get().strip()
        if not w or not en:
            messagebox.showinfo("提示", "字词和英文词都要填写")
            return
        phrase_db.add(w, en)
        self.db_word.delete(0, "end")
        self.db_en.delete(0, "end")
        self._db_refresh()

    def _db_delete(self):
        sel = self.db_tree.selection()
        if not sel:
            return
        word = self.db_tree.item(sel[0], "values")[0]
        phrase_db.remove(word)
        self._db_refresh()

    def _db_import(self):
        path = filedialog.askopenfilename(filetypes=[("JSON 文件", "*.json")])
        if not path:
            return
        try:
            import json
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            n = phrase_db.bulk_import(data, merge=True)
            self._db_refresh()
            self._toast(f"已导入 {n} 条")
        except Exception as e:
            logger.exception(e, "导入词库失败")
            messagebox.showerror("导入失败", str(e))

    def _db_export(self):
        import json
        path = filedialog.asksaveasfilename(defaultextension=".json", initialfile="custom_words.json",
                                            filetypes=[("JSON 文件", "*.json")])
        if not path:
            return
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self._db_all(), f, ensure_ascii=False, indent=2)
        self._toast("词库已导出 ✔")

    def _db_bulk(self):
        raw = simpledialog.askstring("批量粘贴", "每行一条，格式：字词=英文词\n（或用 Tab / 空格分隔）", parent=self)
        if not raw:
            return
        words = {}
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                continue
            sep = "=" if "=" in line else ("\t" if "\t" in line else " ")
            parts = [p.strip() for p in line.split(sep, 1)]
            if len(parts) == 2 and parts[0] and parts[1]:
                words[parts[0]] = parts[1]
        n = phrase_db.bulk_import(words, merge=True)
        self._db_refresh()
        self._toast(f"批量导入 {n} 条")

    def _db_reset(self):
        if not messagebox.askyesno("还原默认", "将清空全部自定义谐音词，恢复软件内置词表，确定？"):
            return
        phrase_db.clear_all()
        self._db_refresh()
        self._toast("已还原默认词表")

    def _open_data_dir(self):
        d = store.APP_DIR
        try:
            os.makedirs(d, exist_ok=True)
            os.startfile(d)
        except Exception as e:
            logger.exception(e, "打开数据目录失败")
            messagebox.showerror("打开失败", str(e))

    # ================= 成就墙 =================
    def _build_achv_page(self):
        c = self.c
        # 销毁旧成就页重建，刷新数据
        old = self.pages.get("achv")
        if old:
            old.destroy()
        page = tk.Frame(self.container, bg=c["bg"])
        self.pages["achv"] = page
        page.place(relx=0, rely=0, relwidth=1, relheight=1)

        badges, unlocked, stats = achievements.evaluate()
        fav_count = len(store.load()["favorites"])

        ov = tk.Frame(page, bg=c["bg"])
        ov.pack(fill="x", padx=4, pady=(14, 10))
        tk.Label(ov, text=f"已解锁 {unlocked} / {len(badges)} 枚徽章",
                 font=(FONT, 15, "bold"), fg=c["ink"], bg=c["bg"]).pack(side="left")
        tk.Label(ov, text=f"最佳连胜 {stats.get('best_streak', 0)} · 收藏 {fav_count} · 转换 {stats.get('convert_count', 0)}",
                 font=(FONT, 11), fg=c["sub"], bg=c["bg"]).pack(side="right")

        grid = tk.Frame(page, bg=c["bg"])
        grid.pack(fill="both", expand=True, padx=4)
        cols = 3
        for i, (name, cond, ok) in enumerate(badges):
            r, col = divmod(i, cols)
            cell = tk.Frame(grid, bg=c["card"], relief="solid", borderwidth=1)
            cell.grid(row=r, column=col, padx=8, pady=8, sticky="nsew")
            grid.grid_columnconfigure(col, weight=1)
            tk.Label(cell, text="🏅" if ok else "🔒", font=(FONT, 28), bg=c["card"]).pack(pady=(18, 6))
            tk.Label(cell, text=name, font=(FONT, 13, "bold"),
                     fg=c["brand"] if ok else c["sub"], bg=c["card"]).pack()
            tk.Label(cell, text=cond, font=(FONT, 10), fg=c["sub"], bg=c["card"],
                     wraplength=220).pack(pady=(4, 18))


if __name__ == "__main__":
    app = App()
    app.mainloop()
