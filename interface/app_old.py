from api.file_sync import sync_files_to_backend
import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
from collections import Counter

from modules.file_manager import (
    list_files, file_category, format_size, advanced_search, sort_files,
    find_duplicates, organize_by_category, apply_rules, process_queue,
    file_metadata, benchmark_search
)
from dsa.trie import Trie
from database.db_manager import (
    initialize_database, log_activity, get_activities, add_favorite,
    remove_favorite, get_favorites, add_recent, get_recent, add_rule,
    get_rules, delete_rule, save_file_record, get_record_count
)

class SmartFileOrganizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart File Organizer | Intelligent File Workspace")
        self.root.geometry("1360x850")
        self.root.minsize(1080, 700)
        self.folder = os.path.join(os.path.dirname(os.path.dirname(__file__)), "test_files")
        os.makedirs(self.folder, exist_ok=True)
        self.dark = False
        self.files = []
        self.visible_files = []
        self.selected_path = None
        initialize_database()
        self._configure_style()
        self._build_shell()
        self.refresh_all()

    def palette(self):
        if self.dark:
            return {"bg":"#101827","panel":"#172338","sidebar":"#0B1424","text":"#E8EEF8",
                    "muted":"#9AAAC0","line":"#2A3A52","accent":"#6C9BFF","soft":"#203553",
                    "green":"#2DBD91","red":"#F07878","input":"#111D30"}
        return {"bg":"#F3F6FB","panel":"#FFFFFF","sidebar":"#17263F","text":"#1B2940",
                "muted":"#718096","line":"#E1E8F0","accent":"#3978F6","soft":"#EAF1FF",
                "green":"#159B72","red":"#D9534F","input":"#FFFFFF"}

    def _configure_style(self):
        p = self.palette()
        self.root.configure(bg=p["bg"])
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=p["panel"], fieldbackground=p["panel"],
                        foreground=p["text"], rowheight=30, borderwidth=0,
                        font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background=p["soft"], foreground=p["text"],
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", p["soft"])],
                  foreground=[("selected", p["text"])])
        style.configure("TCombobox", padding=6)

    def _build_shell(self):
        p = self.palette()
        self.sidebar = tk.Frame(self.root, bg=p["sidebar"], width=225)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        tk.Label(self.sidebar, text="✦  SMART FILE", bg=p["sidebar"], fg="white",
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=20, pady=(25,0))
        tk.Label(self.sidebar, text="INTELLIGENT WORKSPACE", bg=p["sidebar"], fg="#9FB2CC",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=23, pady=(3,25))
        tk.Label(self.sidebar, text="WORKSPACE", bg=p["sidebar"], fg="#8294AE",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=20, pady=(0,8))
        self.nav = {}
        pages = [("Dashboard","▦"),("All Files","▤"),("Organize","✣"),("Smart Search","⌕"),
                 ("Duplicates","⧉"),("Task Queue","⇄"),("Favorites","★"),
                 ("Recent Files","◷"),("Analytics","▥"),("Activity","☷"),
                 ("Settings","⚙")]
        for label, icon in pages:
            b = tk.Button(self.sidebar, text=f"  {icon}   {label}", anchor="w", bd=0,
                          bg=p["sidebar"], fg="#D5DEEA", activebackground="#2B4262",
                          activeforeground="white", padx=16, pady=9,
                          font=("Segoe UI", 9), command=lambda x=label:self.navigate(x))
            b.pack(fill="x", padx=9, pady=1)
            self.nav[label] = b
        tk.Label(self.sidebar, text="PYTHON  •  DSA  •  SQLITE", bg=p["sidebar"],
                 fg="#8294AE", font=("Segoe UI", 8, "bold")).pack(side="bottom", anchor="w", padx=18, pady=18)

        self.main = tk.Frame(self.root, bg=p["bg"])
        self.main.pack(side="left", fill="both", expand=True)
        header = tk.Frame(self.main, bg=p["panel"], height=70)
        header.pack(fill="x")
        header.pack_propagate(False)
        self.page_title = tk.Label(header, text="Dashboard", bg=p["panel"], fg=p["text"],
                                   font=("Segoe UI", 17, "bold"))
        self.page_title.pack(side="left", padx=25)
        tk.Button(header, text="☼  Theme", command=self.toggle_theme, bd=0,
                  bg=p["soft"], fg=p["text"], padx=12, pady=8,
                  font=("Segoe UI", 9, "bold")).pack(side="right", padx=12, pady=14)
        tk.Button(header, text="＋  Choose folder", command=self.choose_folder, bd=0,
                  bg=p["accent"], fg="white", padx=14, pady=8,
                  font=("Segoe UI", 9, "bold")).pack(side="right", pady=14)
        self.folder_label = tk.Label(self.main, text=self.folder, bg=p["bg"], fg=p["muted"],
                                     anchor="w", font=("Segoe UI", 8))
        self.folder_label.pack(fill="x", padx=25, pady=(8,0))
        self.content = tk.Frame(self.main, bg=p["bg"])
        self.content.pack(fill="both", expand=True, padx=25, pady=16)
        self.navigate("Dashboard")

    def toggle_theme(self):
        self.dark = not self.dark
        page = self.page_title.cget("text")
        for w in self.root.winfo_children():
            w.destroy()
        self._configure_style()
        self._build_shell()
        self.navigate(page)

    def choose_folder(self):
        folder = filedialog.askdirectory(initialdir=self.folder)
        if folder:
            self.folder = folder
            self.folder_label.configure(text=folder)
            log_activity("Folder selected", folder)
            self.refresh_all()


    def refresh_all(self):
        # 1. Read the files from the currently selected local folder.
        self.files = list_files(self.folder)

        # 2. Save local file information in the existing SQLite database.
        for path in self.files:
            try:
                metadata = file_metadata(path)
                save_file_record(
                    path,
                    metadata["name"],
                    metadata["size"],
                    metadata["extension"]
                )
            except OSError as error:
                print(f"Could not read file {path}: {error}")

        # 3. Synchronize the same file list with the Node.js/MongoDB backend.
        try:
            result = sync_files_to_backend(self.files)

            if result and result.get("success"):
                print("\\nMongoDB Synchronization Complete!")
                print("Added:", result.get("added", 0))
                print("Updated:", result.get("updated", 0))
                print("Failed:", result.get("failed", 0))
            else:
                message = (
                    result.get("message", "Unknown error")
                    if result else "Backend did not return a response"
                )
                print("MongoDB Synchronization Warning:", message)

        except Exception as error:
            # The desktop application should still work if the backend is offline.
            print("MongoDB Synchronization Warning:", error)

        # 4. Redraw whichever dashboard page is currently open.
        current_page = self.page_title.cget("text")
        self.navigate(current_page)

    def navigate(self, page):
        p = self.palette()
        for key, btn in self.nav.items():
            btn.configure(bg="#2B4262" if key == page else p["sidebar"])
        self.page_title.configure(text=page)
        for child in self.content.winfo_children():
            child.destroy()
        pages = {
            "Dashboard":self.show_dashboard, "All Files":self.show_all_files,
            "Organize":self.show_organize, "Smart Search":self.show_search,
            "Duplicates":self.show_duplicates, "Task Queue":self.show_queue,
            "Favorites":self.show_favorites, "Recent Files":self.show_recent,
            "Analytics":self.show_analytics, "Activity":self.show_activity,
            "Settings":self.show_settings
        }
        pages.get(page, self.show_dashboard)()

    def panel(self, parent=None, padx=16, pady=14):
        p = self.palette()
        f = tk.Frame(parent or self.content, bg=p["panel"], highlightbackground=p["line"],
                     highlightthickness=1, padx=padx, pady=pady)
        return f

    def label(self, parent, text, size=10, bold=False, color=None):
        p = self.palette()
        return tk.Label(parent, text=text, bg=p["panel"], fg=color or p["text"],
                        font=("Segoe UI", size, "bold" if bold else "normal"))

    def intro(self, title, subtitle):
        p = self.palette()
        self.label(self.content, title, 16, True).pack(anchor="w")
        self.label(self.content, subtitle, 9, color=p["muted"]).pack(anchor="w", pady=(4,14))

    def button(self, parent, text, command, primary=False):
        p = self.palette()
        return tk.Button(parent, text=text, command=command, bd=0,
                         bg=p["accent"] if primary else p["soft"],
                         fg="white" if primary else p["text"],
                         activebackground=p["accent"], activeforeground="white",
                         padx=12, pady=7, font=("Segoe UI", 9, "bold"), cursor="hand2")

    def card(self, parent, title, value, note, accent):
        p = self.palette()
        c = tk.Frame(parent, bg=p["panel"], highlightbackground=p["line"], highlightthickness=1)
        tk.Frame(c, bg=accent, height=4).pack(fill="x")
        body = tk.Frame(c, bg=p["panel"], padx=15, pady=12)
        body.pack(fill="both", expand=True)
        self.label(body, title.upper(), 8, True, p["muted"]).pack(anchor="w")
        self.label(body, str(value), 22, True).pack(anchor="w", pady=(5,1))
        self.label(body, note, 8, color=p["muted"]).pack(anchor="w")
        return c

    def make_tree(self, parent, columns=("name","type","category","size","modified"), height=12):
        p = self.palette()
        wrap = tk.Frame(parent, bg=p["panel"])
        wrap.pack(fill="both", expand=True, pady=(10,0))
        tree = ttk.Treeview(wrap, columns=columns, show="headings", height=height)
        heads = {"name":"File name","type":"Extension","category":"Category",
                 "size":"Size","modified":"Modified"}
        widths = {"name":330,"type":95,"category":130,"size":105,"modified":155}
        for col in columns:
            tree.heading(col, text=heads.get(col,col.title()))
            tree.column(col, width=widths.get(col,130), anchor="w")
        vs = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        hs = ttk.Scrollbar(wrap, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vs.set, xscrollcommand=hs.set)
        tree.grid(row=0,column=0,sticky="nsew")
        vs.grid(row=0,column=1,sticky="ns")
        hs.grid(row=1,column=0,sticky="ew")
        wrap.rowconfigure(0,weight=1); wrap.columnconfigure(0,weight=1)
        tree.bind("<<TreeviewSelect>>", lambda e:self._tree_selected(tree))
        tree.bind("<Double-1>", lambda e:self.open_selected(tree))
        return tree

    def fill_tree(self, tree, paths):
        tree.delete(*tree.get_children())
        for path in paths:
            try:
                m = file_metadata(path)
                tree.insert("", "end", iid=path, values=(
                    m["name"], m["extension"], file_category(path), format_size(m["size"]),
                    m["modified"].strftime("%d %b %Y %H:%M")))
            except OSError:
                continue

    def _tree_selected(self, tree):
        selected = tree.selection()
        self.selected_path = selected[0] if selected else None

    def open_selected(self, tree=None):
        path = self.selected_path
        if not path or not os.path.isfile(path):
            messagebox.showinfo("Select a file","Please select a file first.")
            return
        try:
            os.startfile(path)
            add_recent(path)
            log_activity("File opened", path)
        except Exception as exc:
            messagebox.showerror("Open failed", str(exc))

    def details_selected(self):
        path = self.selected_path
        if not path or not os.path.isfile(path):
            messagebox.showinfo("Select a file","Please select a file first.")
            return
        m = file_metadata(path)
        messagebox.showinfo("File details",
            f"Name: {m['name']}\nExtension: {m['extension']}\n"
            f"Category: {file_category(path)}\nSize: {format_size(m['size'])}\n"
            f"Modified: {m['modified']}\n\nLocation:\n{m['path']}")

    def favorite_selected(self):
        path = self.selected_path
        if path and os.path.isfile(path):
            add_favorite(path); log_activity("Favorite added",path)
            messagebox.showinfo("Favorites","File added to favorites.")
        else:
            messagebox.showinfo("Select a file","Select a file first.")

    def show_dashboard(self):
        p=self.palette(); self.intro("Your file workspace","A quick overview of the folder you are managing.")
        total_size=sum(os.path.getsize(x) for x in self.files if os.path.isfile(x))
        counts=Counter(file_category(x) for x in self.files)
        row=tk.Frame(self.content,bg=p["bg"]); row.pack(fill="x")
        items=[("TOTAL FILES",len(self.files),"Files indexed",p["accent"]),
               ("STORAGE USED",format_size(total_size),"Combined file size",p["green"]),
               ("FILE CATEGORIES",len(counts),"Unique categories","#E28B28"),
               ("FAVORITES",len(get_favorites()),"Saved shortcuts","#8B65D6")]
        for i,item in enumerate(items):
            self.card(row,*item).pack(side="left",fill="both",expand=True,padx=(0 if i==0 else 10,0))
        lower=tk.Frame(self.content,bg=p["bg"]); lower.pack(fill="both",expand=True,pady=16)
        left=self.panel(lower); left.pack(side="left",fill="both",expand=True,padx=(0,8))
        self.label(left,"Files in selected folder",11,True).pack(anchor="w")
        tree=self.make_tree(left,height=11); self.fill_tree(tree,sort_files(self.files)[:250])
        right=self.panel(lower); right.pack(side="left",fill="y",padx=(8,0))
        self.label(right,"Quick actions",11,True).pack(anchor="w",pady=(0,12))
        for text,cmd in [("＋  Add / choose folder",self.choose_folder),
                         ("⌕  Search files",lambda:self.navigate("Smart Search")),
                         ("✣  Organize files",lambda:self.navigate("Organize")),
                         ("▥  View analytics",lambda:self.navigate("Analytics"))]:
            self.button(right,text,cmd,True).pack(fill="x",pady=5)
        self.label(right,"CATEGORY BREAKDOWN",8,True,p["muted"]).pack(anchor="w",pady=(18,7))
        for cat,count in counts.most_common():
            self.label(right,f"{cat}:  {count}",9).pack(anchor="w",pady=2)

    def show_all_files(self):
        self.intro("All files","Browse, sort, inspect, open and save favorite files.")
        p=self.palette(); panel=self.panel(); panel.pack(fill="both",expand=True)
        bar=tk.Frame(panel,bg=p["panel"]); bar.pack(fill="x")
        sort=tk.StringVar(value="Name A-Z")
        ttk.Combobox(bar,textvariable=sort,state="readonly",
                     values=["Name A-Z","Name Z-A","Smallest first","Largest first",
                             "Newest first","Oldest first","File type"],width=18).pack(side="left")
        category=tk.StringVar(value="All")
        ttk.Combobox(bar,textvariable=category,state="readonly",
                     values=["All","Documents","Images","Videos","Audio","Code","Archives","Others"],
                     width=15).pack(side="left",padx=8)
        tree=self.make_tree(panel,height=15)
        def refresh(*_):
            paths=[x for x in self.files if category.get()=="All" or file_category(x)==category.get()]
            self.fill_tree(tree,sort_files(paths,sort.get()))
        sort.trace_add("write",refresh); category.trace_add("write",refresh); refresh()
        actions=tk.Frame(panel,bg=p["panel"]); actions.pack(fill="x",pady=(10,0))
        self.button(actions,"File details",self.details_selected).pack(side="left",padx=(0,6))
        self.button(actions,"Open selected",lambda:self.open_selected(tree),True).pack(side="left",padx=6)
        self.button(actions,"Add favorite",self.favorite_selected).pack(side="left",padx=6)
        self.button(actions,"Refresh",self.refresh_all).pack(side="right")

    def show_search(self):
        self.intro("Advanced smart search","Combine filename, extension, category and file-size conditions. Prefix mode uses a Trie.")
        p=self.palette(); panel=self.panel(); panel.pack(fill="x")
        row=tk.Frame(panel,bg=p["panel"]); row.pack(fill="x")
        keyword=tk.StringVar(); ext=tk.StringVar(value="All"); cat=tk.StringVar(value="All")
        mode=tk.StringVar(value="Contains"); minimum=tk.StringVar(value=""); maximum=tk.StringVar(value="")
        def field(label,var,width=16):
            box=tk.Frame(row,bg=p["panel"]); box.pack(side="left",padx=(0,10))
            self.label(box,label,8,True,p["muted"]).pack(anchor="w")
            tk.Entry(box,textvariable=var,width=width,relief="solid",bd=1,
                     font=("Segoe UI",9)).pack(pady=(4,0),ipady=5)
        field("KEYWORD",keyword,20)
        for label,var,values in [("MODE",mode,["Contains","Trie prefix"]),
                                 ("EXTENSION",ext,["All",".pdf",".txt",".docx",".png",".jpg",".py",".java",".mp4"]),
                                 ("CATEGORY",cat,["All","Documents","Images","Videos","Audio","Code","Archives","Others"])]:
            box=tk.Frame(row,bg=p["panel"]); box.pack(side="left",padx=(0,10))
            self.label(box,label,8,True,p["muted"]).pack(anchor="w")
            ttk.Combobox(box,textvariable=var,values=values,state="readonly",width=13).pack(pady=(4,0),ipady=2)
        field("MIN SIZE (BYTES)",minimum,12); field("MAX SIZE (BYTES)",maximum,12)
        result_panel=self.panel(); result_panel.pack(fill="both",expand=True,pady=(12,0))
        tree=self.make_tree(result_panel,height=13)
        status=self.label(result_panel,"Enter search conditions and click Search.",9,color=p["muted"])
        status.pack(anchor="w",pady=(8,0))
        def search():
            try:
                minv=int(minimum.get() or 0); maxv=int(maximum.get()) if maximum.get().strip() else None
                if minv<0 or (maxv is not None and maxv<minv): raise ValueError
            except ValueError:
                messagebox.showerror("Invalid size","Enter valid non-negative sizes. Maximum must be at least minimum."); return
            if mode.get()=="Trie prefix" and keyword.get():
                trie=Trie()
                for path in self.files: trie.insert(os.path.basename(path),path)
                candidates=trie.search_prefix(keyword.get())
            else:
                candidates=self.files
            found=advanced_search(candidates,keyword.get(),ext.get(),cat.get(),minv,maxv)
            self.fill_tree(tree,sort_files(found))
            status.configure(text=f"{len(found)} matching file(s) found.")
            log_activity("Advanced search",f"{len(found)} result(s) for {keyword.get()}")
        self.button(panel,"⌕  Search files",search,True).pack(anchor="w",pady=(12,0))
        actions=tk.Frame(result_panel,bg=p["panel"]); actions.pack(fill="x",pady=(8,0))
        self.button(actions,"Open selected",lambda:self.open_selected(tree),True).pack(side="left",padx=(0,6))
        self.button(actions,"File details",self.details_selected).pack(side="left",padx=6)

    def show_organize(self):
        self.intro("Smart organization","Organize by category or create your own extension-to-folder rules.")
        p=self.palette(); panel=self.panel(); panel.pack(fill="x")
        self.label(panel,"AUTOMATIC CATEGORY ORGANIZATION",10,True).pack(anchor="w")
        self.label(panel,"Moves files from the selected folder's top level into category folders.",9,color=p["muted"]).pack(anchor="w",pady=5)
        self.button(panel,"Organize by file type",self.organize_now,True).pack(anchor="w",pady=8)
        custom=self.panel(); custom.pack(fill="x",pady=12)
        self.label(custom,"CUSTOM ORGANIZATION RULE",10,True).pack(anchor="w")
        row=tk.Frame(custom,bg=p["panel"]); row.pack(fill="x",pady=8)
        ex=tk.StringVar(value=".pdf"); dest=tk.StringVar(value="My_PDFs")
        tk.Entry(row,textvariable=ex,width=14).pack(side="left",ipady=5)
        tk.Label(row,text="  →  folder name / destination  ",bg=p["panel"],fg=p["text"]).pack(side="left")
        tk.Entry(row,textvariable=dest,width=28).pack(side="left",ipady=5)
        def save():
            extension=ex.get().strip().lower()
            if not extension.startswith(".") or len(extension)<2 or not dest.get().strip():
                messagebox.showerror("Invalid rule","Enter an extension such as .pdf and a destination folder."); return
            add_rule(extension,dest.get().strip()); log_activity("Rule added",f"{extension} → {dest.get()}")
            messagebox.showinfo("Rule saved","Custom rule saved.")
            self.navigate("Organize")
        self.button(row,"Save rule",save,True).pack(side="left",padx=8)
        rules_panel=self.panel(); rules_panel.pack(fill="both",expand=True)
        self.label(rules_panel,"SAVED RULES",10,True).pack(anchor="w")
        for rid,extension,destination in get_rules():
            line=tk.Frame(rules_panel,bg=p["panel"]); line.pack(fill="x",pady=3)
            self.label(line,f"{extension}  →  {destination}",9).pack(side="left")
            self.button(line,"Delete",lambda x=rid:(delete_rule(x),self.navigate("Organize"))).pack(side="right")
        self.button(rules_panel,"Apply custom rules",self.apply_custom_rules,True).pack(anchor="w",pady=8)

    def organize_now(self):
        if not messagebox.askyesno("Confirm move","Files in the selected folder's top level will be MOVED into category folders. Continue?"):
            return
        moved=organize_by_category(self.folder)
        log_activity("Files organized",f"{len(moved)} file(s) moved")
        messagebox.showinfo("Organization complete",f"{len(moved)} file(s) moved.")
        self.refresh_all()

    def apply_custom_rules(self):
        rules=[(ext,dest) for _,ext,dest in get_rules()]
        if not rules:
            messagebox.showinfo("No rules","Add a custom rule first."); return
        if not messagebox.askyesno("Confirm rules","Matching files will be moved. Continue?"): return
        moved=apply_rules(self.folder,rules)
        log_activity("Custom rules applied",f"{len(moved)} file(s) moved")
        messagebox.showinfo("Rules applied",f"{len(moved)} file(s) moved.")
        self.refresh_all()

    def show_duplicates(self):
        self.intro("Duplicate manager","Files are considered duplicates only when their size and SHA-256 content hash match.")
        p=self.palette(); panel=self.panel(); panel.pack(fill="both",expand=True)
        self.button(panel,"Scan for duplicates",self.scan_duplicates,True).pack(anchor="w")
        self.duplicate_area=tk.Frame(panel,bg=p["panel"]); self.duplicate_area.pack(fill="both",expand=True,pady=10)
        self.label(self.duplicate_area,"Run a scan to find duplicate file groups.",9,color=p["muted"]).pack(anchor="w")

    def scan_duplicates(self):
        for w in self.duplicate_area.winfo_children(): w.destroy()
        groups=find_duplicates(self.folder)
        p=self.palette()
        if not groups:
            self.label(self.duplicate_area,"No duplicate files found.",10,True).pack(anchor="w")
            return
        for i,group in enumerate(groups,1):
            box=tk.Frame(self.duplicate_area,bg=p["soft"],padx=10,pady=8)
            box.pack(fill="x",pady=5)
            self.label(box,f"Duplicate group {i}  •  {len(group)} files",9,True).pack(anchor="w")
            for path in group:
                self.label(box,path,8,color=p["muted"]).pack(anchor="w",pady=2)
            def delete_one(paths=group):
                choices=[x for x in paths if os.path.exists(x)]
                if len(choices)<2: return
                victim=choices[-1]
                if messagebox.askyesno("Confirm permanent deletion",
                    f"Delete this duplicate permanently?\n\n{victim}\n\nThis cannot be undone."):
                    try:
                        os.remove(victim); log_activity("Duplicate deleted",victim)
                        self.refresh_all(); self.navigate("Duplicates"); self.scan_duplicates()
                    except OSError as exc: messagebox.showerror("Delete failed",str(exc))
            self.button(box,"Delete one copy…",delete_one).pack(anchor="e",pady=4)

    def show_queue(self):
        self.intro("Task queue","Add file paths to a FIFO queue and process them in first-in, first-out order.")
        p=self.palette(); panel=self.panel(); panel.pack(fill="both",expand=True)
        self.queue_paths=list(self.files)
        self.label(panel,f"Pending tasks: {len(self.queue_paths)}",11,True).pack(anchor="w")
        tree=self.make_tree(panel,height=13); self.fill_tree(tree,self.queue_paths)
        row=tk.Frame(panel,bg=p["panel"]); row.pack(fill="x",pady=10)
        def add_files():
            selected=filedialog.askopenfilenames(initialdir=self.folder)
            self.queue_paths.extend(selected); self.fill_tree(tree,self.queue_paths)
        def process():
            completed=process_queue(self.queue_paths)
            self.queue_paths=[]
            log_activity("Queue processed",f"{len(completed)} item(s)")
            self.fill_tree(tree,[])
            messagebox.showinfo("Queue complete",f"Processed {len(completed)} queue item(s).")
            self.navigate("Task Queue")
        self.button(row,"Add files",add_files).pack(side="left",padx=5)
        self.button(row,"Process FIFO queue",process,True).pack(side="left",padx=5)
        self.button(row,"Clear queue",lambda:(self.queue_paths.clear(),self.fill_tree(tree,[]))).pack(side="left",padx=5)

    def show_favorites(self):
        self.intro("Favorites","Your saved important files.")
        p=self.palette(); panel=self.panel(); panel.pack(fill="both",expand=True)
        tree=self.make_tree(panel,height=16)
        paths=[x for x in get_favorites() if os.path.isfile(x)]
        self.fill_tree(tree,paths)
        row=tk.Frame(panel,bg=p["panel"]); row.pack(fill="x",pady=8)
        self.button(row,"Open selected",lambda:self.open_selected(tree),True).pack(side="left",padx=5)
        def remove():
            if self.selected_path:
                remove_favorite(self.selected_path); log_activity("Favorite removed",self.selected_path); self.navigate("Favorites")
        self.button(row,"Remove favorite",remove).pack(side="left",padx=5)

    def show_recent(self):
        self.intro("Recent files","Files opened through this application.")
        p=self.palette(); panel=self.panel(); panel.pack(fill="both",expand=True)
        tree=self.make_tree(panel,height=16)
        self.fill_tree(tree,[x for x in get_recent() if os.path.isfile(x)])
        self.button(panel,"Open selected",lambda:self.open_selected(tree),True).pack(anchor="w",pady=8)

    def show_analytics(self):
        self.intro("Storage analytics","A live breakdown of the selected folder.")
        p=self.palette(); files=[x for x in self.files if os.path.isfile(x)]
        total=sum(os.path.getsize(x) for x in files)
        counts=Counter(file_category(x) for x in files)
        sizes=Counter()
        for path in files:
            try: sizes[file_category(path)]+=os.path.getsize(path)
            except OSError: pass
        row=tk.Frame(self.content,bg=p["bg"]); row.pack(fill="x")
        self.card(row,"Total files",len(files),"Indexed files",p["accent"]).pack(side="left",fill="x",expand=True,padx=(0,8))
        self.card(row,"Total storage",format_size(total),"Combined size",p["green"]).pack(side="left",fill="x",expand=True,padx=8)
        largest=sorted(files,key=lambda x:os.path.getsize(x),reverse=True)[:5]
        body=self.panel(); body.pack(fill="both",expand=True,pady=12)
        self.label(body,"STORAGE BY CATEGORY",10,True).pack(anchor="w")
        canvas=tk.Canvas(body,height=230,bg=p["panel"],highlightthickness=0)
        canvas.pack(fill="x",pady=8)
        colors=["#3978F6","#19A77A","#E28B28","#8B65D6","#D65D8A","#64748B"]
        max_size=max(sizes.values(),default=1)
        y=15
        for i,(cat,value) in enumerate(sizes.most_common()):
            color=colors[i%len(colors)]
            canvas.create_text(8,y+8,text=cat,anchor="w",fill=p["text"],font=("Segoe UI",9,"bold"))
            canvas.create_rectangle(130,y,520,y+16,fill=p["soft"],outline="")
            canvas.create_rectangle(130,y,130+390*value/max_size,y+16,fill=color,outline="")
            canvas.create_text(535,y+8,text=format_size(value),anchor="w",fill=p["muted"],font=("Segoe UI",8))
            y+=34
        self.label(body,"LARGEST FILES",10,True).pack(anchor="w",pady=(8,5))
        for path in largest:
            self.label(body,f"{os.path.basename(path)}   •   {format_size(os.path.getsize(path))}",9).pack(anchor="w",pady=2)

    def show_activity(self):
        self.intro("Activity history","A record of actions performed in this application.")
        p=self.palette(); panel=self.panel(); panel.pack(fill="both",expand=True)
        tree=self.make_tree(panel,columns=("action","details","time"),height=17)
        for action,details,created in get_activities():
            tree.insert("","end",values=(action,details,created))

    def show_settings(self):
        self.intro("Settings and project information","Manage the appearance and learn about the DSA concepts used.")
        p=self.palette(); panel=self.panel(); panel.pack(fill="x")
        self.label(panel,"APPEARANCE",11,True).pack(anchor="w")
        self.label(panel,"Switch between light and dark themes using the Theme button in the top bar.",9,color=p["muted"]).pack(anchor="w",pady=6)
        self.button(panel,"Toggle theme",self.toggle_theme,True).pack(anchor="w",pady=6)
        info=self.panel(); info.pack(fill="x",pady=12)
        self.label(info,"DATA STRUCTURES & ALGORITHMS",11,True).pack(anchor="w")
        for line in ["Trie: filename prefix search","Queue (deque): FIFO task processing",
                     "Hashing (SHA-256): duplicate content verification",
                     "Sorting: name, size, date and extension ordering",
                     "Dictionary / Counter: category and storage analytics",
                     "SQLite: favorites, recent files, custom rules and activity history"]:
            self.label(info,"•  "+line,9).pack(anchor="w",pady=3)
        self.label(info,"PERFORMANCE TEST",10,True).pack(anchor="w",pady=(12,5))
        def bench():
            result,ms=benchmark_search(self.files,"a")
            messagebox.showinfo("Search benchmark",f"Linear filename scan found {len(result)} match(es) in {ms:.3f} ms across {len(self.files)} files.")
            log_activity("Performance benchmark",f"{ms:.3f} ms; {len(self.files)} files")
        self.button(info,"Run search benchmark",bench).pack(anchor="w",pady=5)

def run():
    root=tk.Tk()
    app=SmartFileOrganizer(root)
    root.mainloop()

if __name__ == "__main__":
    run()
