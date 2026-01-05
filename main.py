import os
import PyPDF2
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PyPDF2 import PdfReader, PdfWriter

# 定义PDF处理核心类，封装所有功能 + 加宽3倍的右侧日志窗口
class PdfToolBox:
    def __init__(self, root):
        self.root = root
        self.root.title("Python PDF工具箱 - 读取/拆分/合并 + 加宽日志记录")
        self.root.geometry("1250x500")  # 加宽主窗口，适配3倍宽度日志区
        self.root.resizable(False, False) # 固定窗口大小
        
        # 存储选中的PDF文件路径
        self.pdf_file_path = tk.StringVar()
        self.pdf_merge_list = tk.StringVar(value="待选择合并文件")
        # 初始化组件(包含加宽3倍的右侧日志)
        self._init_widgets()

    # 初始化图形化界面组件 + 右侧【加宽3倍】独立日志窗口
    def _init_widgets(self):
        # ========== 左侧 功能主区域 (占700宽度，不变) ==========
        main_frame = tk.Frame(self.root, width=700, height=500)
        main_frame.place(x=0, y=0)

        # ========== 1. PDF读取功能区 ==========
        frame_read = ttk.LabelFrame(main_frame, text="📖 PDF读取与信息查看", padding=10)
        frame_read.place(x=20, y=20, width=660, height=120)
        
        ttk.Label(frame_read, text="选择PDF文件：").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Entry(frame_read, textvariable=self.pdf_file_path, width=50).grid(row=0, column=1, padx=5)
        ttk.Button(frame_read, text="浏览文件", command=self._select_pdf).grid(row=0, column=2)
        ttk.Button(frame_read, text="读取PDF信息", command=self._read_pdf_info).grid(row=0, column=3, padx=5)
        
        self.pdf_info_text = tk.Text(frame_read, width=75, height=3, state="disabled")
        self.pdf_info_text.grid(row=1, column=0, columnspan=4, pady=5)

        # ========== 2. PDF拆分功能区 ==========
        frame_split = ttk.LabelFrame(main_frame, text="✂️ PDF拆分功能", padding=10)
        frame_split.place(x=20, y=160, width=660, height=140)
        
        ttk.Label(frame_split, text="拆分方式：").grid(row=0, column=0, sticky="w", pady=5)
        self.split_type = tk.StringVar(value="single")
        ttk.Radiobutton(frame_split, text="按单页拆分(每页1个PDF)", variable=self.split_type, value="single").grid(row=0, column=1, padx=5)
        ttk.Radiobutton(frame_split, text="按页码范围拆分", variable=self.split_type, value="range").grid(row=0, column=2, padx=5)
        
        ttk.Label(frame_split, text="页码范围(例: 2-5)：").grid(row=1, column=0, sticky="w", pady=5)
        self.split_range = ttk.Entry(frame_split, width=20)
        self.split_range.grid(row=1, column=1, padx=5)
        ttk.Button(frame_split, text="执行拆分", command=self._split_pdf).grid(row=1, column=2, padx=5)

        # ========== 3. PDF合并功能区 ==========
        frame_merge = ttk.LabelFrame(main_frame, text="📑 PDF合并功能", padding=10)
        frame_merge.place(x=20, y=320, width=660, height=160)
        
        ttk.Button(frame_merge, text="添加PDF文件", command=self._add_merge_pdf).grid(row=0, column=0, pady=5)
        ttk.Button(frame_merge, text="清空列表", command=self._clear_merge_list).grid(row=0, column=1, padx=5)
        ttk.Button(frame_merge, text="执行合并", command=self._merge_pdf).grid(row=0, column=2, padx=5)
        
        self.merge_list_text = tk.Text(frame_merge, width=75, height=5, state="normal")
        self.merge_list_text.grid(row=1, column=0, columnspan=3, pady=5)
        self.merge_list_text.insert(tk.END, "待选择合并文件")
        self.merge_list_text.config(state="disabled")
        self.merge_files = []

        # ========== ✅ 右侧 独立日志窗口 【核心修改：宽度增大3倍】 ==========
        log_frame = ttk.LabelFrame(self.root, text="📜 操作日志/错误详情/解决方案", padding=8)
        log_frame.place(x=700, y=20, width=530, height=460)  # 宽度从185 → 530 增大3倍+
        
        # 日志文本框：宽度拉满、自动换行、带滚动条，内容完整展示
        self.log_text = tk.Text(log_frame, width=68, height=25, state="disabled", wrap=tk.WORD, font=("宋体",9))
        self.log_text.grid(row=0, column=0, sticky="nsew")
        
        # 日志滚动条
        log_scroll = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        log_scroll.grid(row=0, column=1, sticky="ns")
        self.log_text.config(yscrollcommand=log_scroll.set)
        
        # 清空日志按钮
        ttk.Button(log_frame, text="清空日志", command=self._clear_log).grid(row=1, column=0, pady=5, columnspan=2)

    # ========== 日志打印核心方法 ==========
    def print_log(self, content, level="info"):
        """
        打印日志到右侧加宽日志窗口
        :param content: 日志内容
        :param level: 日志级别 info=普通信息 green, success=成功 green, error=错误 red
        """
        self.log_text.config(state="normal")
        # 日志前缀+颜色配置
        if level == "info":
            prefix = "[信息] "
            self.log_text.insert(tk.END, prefix + content + "\n", "info")
        elif level == "success":
            prefix = "[成功] ✔ "
            self.log_text.insert(tk.END, prefix + content + "\n", "success")
        elif level == "error":
            prefix = "[错误] ❌ "
            self.log_text.insert(tk.END, prefix + content + "\n", "error")
        # 设置日志颜色
        self.log_text.tag_config("info", foreground="#000000")
        self.log_text.tag_config("success", foreground="#008800")
        self.log_text.tag_config("error", foreground="#FF0000")
        # 滚动到最新日志
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")

    # ========== 清空日志 ==========
    def _clear_log(self):
        self.log_text.config(state="normal")
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state="disabled")
        self.print_log("日志已清空", level="info")

    # ========== 清空合并列表 ==========
    def _clear_merge_list(self):
        self.merge_files = []
        self.merge_list_text.config(state="normal")
        self.merge_list_text.delete(1.0, tk.END)
        self.merge_list_text.insert(tk.END, "待选择合并文件")
        self.merge_list_text.config(state="disabled")
        self.print_log("已清空PDF合并列表")

    # 选择单个PDF文件（读取/拆分用）
    def _select_pdf(self):
        file_path = filedialog.askopenfilename(
            title="选择PDF文件",
            filetypes=[("PDF文件", "*.pdf"), ("所有文件", "*.*")]
        )
        if file_path:
            self.pdf_file_path.set(file_path)
            self.print_log(f"已选择PDF文件：{os.path.basename(file_path)}")
        else:
            self.print_log("取消选择PDF文件", level="info")

    # 读取PDF文件信息 + 日志打印
    def _read_pdf_info(self):
        file_path = self.pdf_file_path.get()
        self.print_log("开始执行【PDF信息读取】操作")
        if not file_path or not os.path.exists(file_path):
            err_msg = "请先选择有效的PDF文件！"
            err_solve = "解决方案：点击【浏览文件】选择电脑中存在的PDF格式文件"
            self.print_log(err_msg, level="error")
            self.print_log(err_solve, level="error")
            messagebox.showerror("错误", err_msg)
            return
        
        try:
            # 读取PDF核心信息
            pdf_reader = PdfReader(file_path)
            pdf_page_count = len(pdf_reader.pages)  # 获取PDF总页数
            pdf_file_size = round(os.path.getsize(file_path) / 1024 / 1024, 2)  # 文件大小(MB)
            pdf_is_encrypted = pdf_reader.is_encrypted  # 是否加密
            
            # 拼接信息并展示
            info_content = f"📌 PDF文件路径：{file_path}\n"
            info_content += f"📄 总页数：{pdf_page_count} 页\n"
            info_content += f"📊 文件大小：{pdf_file_size} MB\n"
            info_content += f"🔐 是否加密：{'是' if pdf_is_encrypted else '否'}"
            
            self.pdf_info_text.config(state="normal")
            self.pdf_info_text.delete(1.0, tk.END)
            self.pdf_info_text.insert(tk.END, info_content)
            self.pdf_info_text.config(state="disabled")
            
            self.print_log(f"PDF信息读取完成，共{pdf_page_count}页，大小{pdf_file_size}MB", level="success")
            if pdf_is_encrypted:
                self.print_log("注意：该PDF文件已加密，部分操作可能受限")
            
        except PyPDF2.errors.PdfReadError as e:
            err_msg = f"PDF文件损坏/格式错误，无法读取！详情：{str(e)}"
            err_solve = "解决方案：1.确认PDF文件未损坏 2.重新下载/保存该PDF 3.用PDF阅读器打开验证是否正常"
            self.print_log(err_msg, level="error")
            self.print_log(err_solve, level="error")
            messagebox.showerror("读取失败", err_msg)
        except PermissionError as e:
            err_msg = f"文件权限不足，无法读取！详情：{str(e)}"
            err_solve = "解决方案：1.关闭正在打开该PDF的软件 2.以管理员身份运行本程序 3.更换文件保存路径"
            self.print_log(err_msg, level="error")
            self.print_log(err_solve, level="error")
            messagebox.showerror("读取失败", err_msg)
        except Exception as e:
            err_msg = f"读取PDF出错：{str(e)}"
            err_solve = "解决方案：检查文件是否为标准PDF格式，文件路径是否包含中文/特殊字符"
            self.print_log(err_msg, level="error")
            self.print_log(err_solve, level="error")
            messagebox.showerror("读取失败", err_msg)

    # PDF拆分核心功能 + 完整日志+错误解决方案
    def _split_pdf(self):
        file_path = self.pdf_file_path.get()
        self.print_log("开始执行【PDF拆分】操作")
        if not file_path or not os.path.exists(file_path):
            err_msg = "请先选择有效的PDF文件！"
            err_solve = "解决方案：点击【浏览文件】选择电脑中存在的PDF格式文件"
            self.print_log(err_msg, level="error")
            self.print_log(err_solve, level="error")
            messagebox.showerror("错误", err_msg)
            return
        
        save_dir = filedialog.askdirectory(title="选择拆分后的文件保存目录")
        if not save_dir:
            self.print_log("取消选择保存目录，拆分操作终止", level="info")
            return
        
        try:
            pdf_reader = PdfReader(file_path)
            pdf_page_count = len(pdf_reader.pages)
            file_name = os.path.basename(file_path).split(".")[0]  # 获取原文件名
            self.print_log(f"待拆分PDF：{file_name}.pdf，总页数：{pdf_page_count}页")
            
            if self.split_type.get() == "single":
                # 方式1：按单页拆分，每页生成一个独立PDF
                self.print_log("拆分方式：按单页拆分，每页生成1个独立PDF文件")
                for page_num in range(pdf_page_count):
                    pdf_writer = PdfWriter()
                    pdf_writer.add_page(pdf_reader.pages[page_num])
                    # 生成新文件名：原文件名_第X页.pdf
                    new_file = os.path.join(save_dir, f"{file_name}_第{page_num+1}页.pdf")
                    with open(new_file, "wb") as f:
                        pdf_writer.write(f)
                self.print_log(f"拆分完成！共拆分为 {pdf_page_count} 个PDF文件，保存至：{save_dir}", level="success")
                messagebox.showinfo("成功", f"✅ 拆分完成！共拆分为 {pdf_page_count} 个PDF文件")
            
            else:
                # 方式2：按页码范围拆分，支持 例如 2-5、1-3 格式
                range_str = self.split_range.get().strip()
                self.print_log(f"拆分方式：按页码范围拆分，输入范围：{range_str}")
                if "-" not in range_str:
                    err_msg = "页码范围格式错误！正确格式：起始页-结束页，例：2-5"
                    err_solve = "解决方案：输入类似 1-3 / 5-10 的格式，必须包含英文减号，无空格"
                    self.print_log(err_msg, level="error")
                    self.print_log(err_solve, level="error")
                    messagebox.showerror("错误", err_msg)
                    return
                
                start_page, end_page = range_str.split("-")
                if not start_page.isdigit() or not end_page.isdigit():
                    err_msg = "页码必须为纯数字！不能包含字母/空格/符号"
                    err_solve = "解决方案：仅输入数字+英文减号，例如 3-8，不要输入其他字符"
                    self.print_log(err_msg, level="error")
                    self.print_log(err_solve, level="error")
                    messagebox.showerror("错误", err_msg)
                    return
                
                start_page = int(start_page) - 1  # PyPDF2是0索引，页码要减1
                end_page = int(end_page) - 1
                
                # 校验页码合法性
                if start_page < 0 or end_page >= pdf_page_count or start_page > end_page:
                    err_msg = f"页码范围无效！该PDF共{pdf_page_count}页，输入的范围超出有效页码"
                    err_solve = f"解决方案：输入的页码范围必须在 1-{pdf_page_count} 之间，且起始页≤结束页"
                    self.print_log(err_msg, level="error")
                    self.print_log(err_solve, level="error")
                    messagebox.showerror("错误", err_msg)
                    return
                
                # 执行范围拆分
                pdf_writer = PdfWriter()
                self.print_log(f"开始拆分：第{start_page+1}页 至 第{end_page+1}页")
                for page_num in range(start_page, end_page + 1):
                    pdf_writer.add_page(pdf_reader.pages[page_num])
                
                new_file = os.path.join(save_dir, f"{file_name}_第{start_page+1}-{end_page+1}页.pdf")
                with open(new_file, "wb") as f:
                    pdf_writer.write(f)
                self.print_log(f"拆分完成！生成文件：{os.path.basename(new_file)}，保存至：{save_dir}", level="success")
                messagebox.showinfo("成功", f"✅ 拆分完成！生成文件：{new_file}")
        
        except PyPDF2.errors.PdfReadError as e:
            err_msg = f"PDF文件损坏，无法拆分！详情：{str(e)}"
            err_solve = "解决方案：1.用PDF阅读器打开验证文件是否正常 2.重新保存PDF文件 3.修复PDF文件后再尝试"
            self.print_log(err_msg, level="error")
            self.print_log(err_solve, level="error")
            messagebox.showerror("拆分失败", err_msg)
        except PermissionError as e:
            err_msg = f"保存目录权限不足，无法写入文件！详情：{str(e)}"
            err_solve = "解决方案：1.更换保存目录（如桌面） 2.以管理员身份运行本程序 3.关闭目录内的占用软件"
            self.print_log(err_msg, level="error")
            self.print_log(err_solve, level="error")
            messagebox.showerror("拆分失败", err_msg)
        except Exception as e:
            err_msg = f"拆分PDF出错：{str(e)}"
            err_solve = "解决方案：检查PDF文件是否加密/损坏，保存路径是否包含中文/特殊字符"
            self.print_log(err_msg, level="error")
            self.print_log(err_solve, level="error")
            messagebox.showerror("拆分失败", err_msg)

    # 添加要合并的PDF文件 + 日志打印
    def _add_merge_pdf(self):
        file_paths = filedialog.askopenfilenames(
            title="选择要合并的PDF文件(可多选)",
            filetypes=[("PDF文件", "*.pdf"), ("所有文件", "*.*")]
        )
        if file_paths:
            self.merge_files.extend(file_paths)
            self.merge_list_text.config(state="normal")
            self.merge_list_text.delete(1.0, tk.END)
            self.merge_list_text.insert(tk.END, "📋 待合并PDF列表（合并顺序如下）：\n")
            for idx, file in enumerate(self.merge_files, 1):
                self.merge_list_text.insert(tk.END, f"{idx}. {os.path.basename(file)}\n")
            self.merge_list_text.config(state="disabled")
            self.print_log(f"成功添加 {len(file_paths)} 个PDF文件到合并列表，当前列表共{len(self.merge_files)}个文件")
        else:
            self.print_log("取消选择PDF文件，未添加到合并列表", level="info")

    # PDF合并核心功能 + 完整日志+错误解决方案
    def _merge_pdf(self):
        self.print_log("开始执行【PDF合并】操作")
        if not self.merge_files:
            err_msg = "合并列表为空，请先添加要合并的PDF文件！"
            err_solve = "解决方案：点击【添加PDF文件】按钮，选择需要合并的PDF文件（可多选）"
            self.print_log(err_msg, level="error")
            self.print_log(err_solve, level="error")
            messagebox.showerror("错误", err_msg)
            return
        
        # 选择合并后的保存路径和文件名
        save_file = filedialog.asksaveasfilename(
            title="保存合并后的PDF文件",
            defaultextension=".pdf",
            filetypes=[("PDF文件", "*.pdf"), ("所有文件", "*.*")]
        )
        if not save_file:
            self.print_log("取消选择保存路径，合并操作终止", level="info")
            return
        
        try:
            pdf_writer = PdfWriter()
            self.print_log(f"待合并PDF数量：{len(self.merge_files)} 个，按列表顺序合并")
            # 按选择顺序合并所有PDF
            for idx, file_path in enumerate(self.merge_files, 1):
                self.print_log(f"正在处理第{idx}个PDF：{os.path.basename(file_path)}")
                pdf_reader = PdfReader(file_path)
                # 遍历当前PDF的所有页，添加到新PDF中
                for page in pdf_reader.pages:
                    pdf_writer.add_page(page)
            
            # 写入合并后的文件
            with open(save_file, "wb") as f:
                pdf_writer.write(f)
            
            self.print_log(f"合并完成！共合并 {len(self.merge_files)} 个PDF文件，保存至：{save_file}", level="success")
            messagebox.showinfo("成功", f"✅ 合并完成！共合并 {len(self.merge_files)} 个PDF文件\n保存路径：{save_file}")
            # 合并完成后清空列表
            self._clear_merge_list()
        
        except PyPDF2.errors.PdfReadError as e:
            err_msg = f"合并失败：某一个PDF文件损坏/格式错误！详情：{str(e)}"
            err_solve = "解决方案：1.逐个打开PDF文件验证是否正常 2.移除损坏的PDF文件后重新合并 3.修复损坏的PDF"
            self.print_log(err_msg, level="error")
            self.print_log(err_solve, level="error")
            messagebox.showerror("合并失败", err_msg)
        except PermissionError as e:
            err_msg = f"保存失败：权限不足，无法写入合并后的文件！详情：{str(e)}"
            err_solve = "解决方案：1.更换保存路径（如桌面） 2.关闭目标路径下的同名文件 3.以管理员身份运行程序"
            self.print_log(err_msg, level="error")
            self.print_log(err_solve, level="error")
            messagebox.showerror("合并失败", err_msg)
        except Exception as e:
            err_msg = f"合并PDF出错：{str(e)}"
            err_solve = "解决方案：检查PDF文件是否加密，文件路径是否包含中文/特殊字符，是否有同名文件被占用"
            self.print_log(err_msg, level="error")
            self.print_log(err_solve, level="error")
            messagebox.showerror("合并失败", err_msg)

# 程序入口
if __name__ == "__main__":
    # 解决PyPDF2的警告信息（可选，不影响功能）
    os.environ["PYTHONWARNINGS"] = "ignore::DeprecationWarning"
    root = tk.Tk()
    app = PdfToolBox(root)
    root.mainloop()