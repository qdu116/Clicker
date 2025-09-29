import tkinter as tk
from tkinter import font
from pynput import mouse
import json
import os
from datetime import datetime, time
import threading
import time as time_module
import math

class MouseCounterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("木鱼计数器")
        self.root.geometry("300x400")
        self.root.resizable(False, False)
        
        # 设置窗口透明度（可选）
        self.root.attributes('-alpha', 0.95)
        
        # 设置窗口置顶
        self.root.attributes('-topmost', True)
        
        # 确保中文正常显示
        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="SimHei", size=10)
        self.root.option_add("*Font", self.default_font)
        
        # 初始化变量
        self.click_count = 0
        self.last_reset_date = None
        self.data_file = "mouse_counter_data.json"
        self.merit_labels = []
        self.fish_image = None  # 存储木鱼图片
        
        # 创建UI（必须先创建UI，确保count_label存在）
        self.create_ui()
        
        # 加载数据
        self.load_data()
        
        # 检查是否需要重置计数
        self.check_reset_count()
        
        # 启动鼠标监听
        self.start_mouse_listener()
        
        # 启动日期检查线程
        self.start_date_check_thread()
        
    def create_ui(self):
        # 创建标题
        title_frame = tk.Frame(self.root)
        title_frame.pack(pady=10)
        title_label = tk.Label(title_frame, text="木鱼计数器", font=("SimHei", 16, "bold"))
        title_label.pack()
        
        # 创建木鱼区域
        self.fish_frame = tk.Frame(self.root, width=200, height=200)
        self.fish_frame.pack(pady=10)
        self.fish_frame.pack_propagate(False)
        
        # 创建黑白木鱼（使用Canvas绘制）
        self.canvas = tk.Canvas(self.fish_frame, bg="white", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # 尝试加载用户提供的木鱼图片
        self.load_user_image()
        
        # 绘制木鱼
        self.draw_wooden_fish()
        
        # 创建计数器显示
        counter_frame = tk.Frame(self.root)
        counter_frame.pack(pady=10)
        self.count_label = tk.Label(counter_frame, text=f"今日功德: {self.click_count}", font=("SimHei", 14))
        self.count_label.pack()
        
        # 创建功德显示区域
        self.merit_frame = tk.Frame(self.root)
        self.merit_frame.pack(fill=tk.BOTH, expand=True)
        
    def draw_wooden_fish(self):
        # 清除canvas
        self.canvas.delete("all")
        
        # 获取canvas尺寸
        width = self.canvas.winfo_width() or 200
        height = self.canvas.winfo_height() or 200
        
        # 显示用户图片或提示信息
        if self.fish_image:
            # 显示用户图片
            self.canvas.create_image(width // 2, height // 2, image=self.fish_image)
        else:
            # 图片加载失败时显示提示信息
            self.canvas.create_text(width // 2, height // 2, text="图片加载失败", font=("SimHei", 12), fill="red")
        
        # 绑定画布大小变化事件
        self.canvas.bind("<Configure>", lambda e: self.draw_wooden_fish())
        
    def start_mouse_listener(self):
        # 创建鼠标监听器
        def on_click(x, y, button, pressed):
            if pressed:
                self.handle_mouse_click()
        
        # 在单独的线程中启动监听器
        self.listener = mouse.Listener(on_click=on_click)
        self.listener.daemon = True
        self.listener.start()
    
    def load_user_image(self):
        import sys
        import os
        
        # 添加调试信息
        print(f"当前工作目录: {os.getcwd()}")
        print(f"Python可执行文件路径: {sys.executable}")
        
        try:
            # 检查是否有_MEIPASS环境变量（PyInstaller打包后的情况）
            if hasattr(sys, '_MEIPASS'):
                print(f"PyInstaller临时目录: {sys._MEIPASS}")
                # 检查临时目录中是否有图片
                temp_image_path = os.path.join(sys._MEIPASS, "1.jpg")
                print(f"临时目录中的图片路径: {temp_image_path}")
                print(f"临时目录中的图片是否存在: {os.path.exists(temp_image_path)}")
        except Exception as e:
            print(f"检查_MEIPASS时出错: {e}")
        
        # 检查当前目录下的图片
        current_image_path = "1.jpg"
        print(f"当前目录中的图片路径: {os.path.abspath(current_image_path)}")
        print(f"当前目录中的图片是否存在: {os.path.exists(current_image_path)}")
        
        # 尝试直接使用当前目录下的图片（最简单可靠的方法）
        if os.path.exists(current_image_path):
            try:
                # 加载图片
                image = tk.PhotoImage(file=current_image_path)
                # 调整图片大小以适应canvas
                self.fish_image = image.subsample(max(1, image.width()//200), max(1, image.height()//200))
                print("成功加载图片")
                return
            except Exception as e:
                print(f"加载1.jpg文件失败: {e}")
                # 尝试使用备用图片加载方式
                try:
                    from PIL import Image, ImageTk
                    # 尝试用PIL加载图片（如果有PIL库）
                    pil_image = Image.open(current_image_path)
                    # 转换为tkinter可用的格式
                    image = ImageTk.PhotoImage(pil_image)
                    self.fish_image = image
                    print("使用PIL成功加载图片")
                    return
                except ImportError:
                    print("未安装PIL库")
                except Exception as e:
                    print(f"使用PIL加载图片也失败: {e}")
        else:
            print(f"图片文件不存在: {current_image_path}")
        
        # 如果所有加载方式都失败，设置一个简单的文本替代
        self.fish_image = None
        print("无法加载图片，将显示文本替代")
        
    def handle_mouse_click(self):
        # 增加计数
        self.click_count += 1
        
        # 更新显示
        self.count_label.config(text=f"今日功德: {self.click_count}")
        
        # 保存数据
        self.save_data()
        
        # 播放木鱼动画
        self.animate_wooden_fish()
        
        # 创建功德+效果
        self.create_merit_effect()
        
        # 创建点击时的+1效果
        self.create_plus_one_effect()
        
    def create_plus_one_effect(self):
        # 创建+1标签，使用小一点的字体和黑色
        plus_one_label = tk.Label(
            self.count_label.master,  # 使用与计数器相同的父窗口
            text="+1",
            font=("SimHei", 10),  # 小一点的字体
            fg="black",  # 黑色文字
            bg="white",  # 白色背景，确保在任何背景下都能看到
            bd=1,  # 边框
            relief="solid"  # 实线边框
        )
        
        # 确保标签在最顶层
        plus_one_label.lift()
        
        # 获取计数器标签的绝对位置
        # 使用winfo_rootx()和winfo_rooty()获取窗口在屏幕上的绝对位置
        root_x = self.root.winfo_x()
        root_y = self.root.winfo_y()
        
        # 获取计数器框架的相对位置
        counter_frame_x = self.count_label.master.winfo_x()
        counter_frame_y = self.count_label.master.winfo_y()
        
        # 计算+1标签的位置，使用固定位置确保始终可见
        label_x = counter_frame_x + 140  # 稍微调整位置使其更明显
        label_y = counter_frame_y - 10   # 向上偏移更多，使其更醒目
        
        # 放置标签
        plus_one_label.place(x=label_x, y=label_y)
        
        # 强制更新UI，确保标签立即显示
        self.root.update_idletasks()
        
        # 启动+1效果动画
        self.animate_plus_one_effect(plus_one_label)
        
    def animate_plus_one_effect(self, label):
        # 定义动画步骤，增加动画持续时间和可见性
        def animate(step=0):
            # 检查标签是否存在
            if not label.winfo_exists():
                return
                
            # 总共动画100步，延长动画时间
            if step >= 100:
                label.destroy()
                return
                
            # 计算新的位置（向上移动）
            current_y = label.winfo_y()
            new_y = current_y - 0.7  # 减慢移动速度
            
            # 重新放置标签
            current_x = label.winfo_x()
            label.place(x=current_x, y=new_y)
            
            # 继续动画
            self.root.after(15, lambda: animate(step + 1))
            
        # 开始动画
        animate()
        
    def animate_wooden_fish(self):
        # 缩放动画
        def scale_fish(scale_factor):
            # 清除canvas
            self.canvas.delete("all")
            
            # 获取canvas尺寸
            width = self.canvas.winfo_width() or 200
            height = self.canvas.winfo_height() or 200
            
            # 使用用户图片进行缩放动画
            if self.fish_image:
                # 计算缩放后的图片大小
                img_width = int(self.fish_image.width() * scale_factor)
                img_height = int(self.fish_image.height() * scale_factor)
                
                # 显示缩放后的图片
                center_x, center_y = width // 2, height // 2
                self.canvas.create_image(center_x, center_y, image=self.fish_image)
            else:
                # 图片加载失败时显示提示信息
                self.canvas.create_text(width // 2, height // 2, text="图片加载失败", font=("SimHei", 12), fill="red")
        
        # 执行缩放动画
        scale_fish(1.1)  # 放大
        self.root.after(100, lambda: scale_fish(1.0))  # 恢复原始大小
        
    def create_merit_effect(self):
        # 创建功德+文本
        merit_label = tk.Label(
            self.merit_frame,
            text=f"功德+{self.click_count}",
            font=("SimHei", 12, "bold"),
            fg="black"
        )
        
        # 放置在随机位置
        import random
        x = random.randint(50, 200)
        y = 0
        merit_label.place(x=x, y=y)
        
        # 添加到列表以便后续管理
        self.merit_labels.append((merit_label, 0))
        
        # 启动飘动动画
        self.animate_merit_effect(merit_label, y)
        
    def animate_merit_effect(self, label, y):
        if y < -100:
            # 动画结束，移除标签
            if label in [item[0] for item in self.merit_labels]:
                label.destroy()
                self.merit_labels = [item for item in self.merit_labels if item[0] != label]
            return
        
        # 更新位置和透明度
        y -= 2
        alpha = max(0, (100 + y) / 100)
        
        # Tkinter不直接支持透明度，但我们可以通过改变字体颜色的深浅来模拟
        color_value = int(alpha * 255)
        hex_color = f"#{color_value:02x}{color_value:02x}{color_value:02x}"
        
        label.place(y=y)
        label.config(fg=hex_color)
        
        # 继续动画
        self.root.after(30, lambda: self.animate_merit_effect(label, y))
        
    def load_data(self):
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.last_reset_date = datetime.fromisoformat(data['last_reset_date'])
                    self.click_count = data['click_count']
                    # 更新显示
                    self.count_label.config(text=f"今日功德: {self.click_count}")
            else:
                # 首次运行，初始化数据
                self.reset_count()
        except Exception as e:
            print(f"加载数据时出错: {e}")
            self.reset_count()
            
    def save_data(self):
        try:
            data = {
                'click_count': self.click_count,
                'last_reset_date': self.last_reset_date.isoformat()
            }
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存数据时出错: {e}")
            
    def reset_count(self):
        self.click_count = 0
        self.last_reset_date = datetime.now()
        self.count_label.config(text=f"今日功德: {self.click_count}")
        self.save_data()
        
    def check_reset_count(self):
        now = datetime.now()
        today = datetime(now.year, now.month, now.day)
        
        if self.last_reset_date.date() < today.date():
            self.reset_count()
            
    def start_date_check_thread(self):
        def check_date_periodically():
            while True:
                time_module.sleep(1)  # 每秒检查一次
                now = datetime.now()
                # 检查是否是一天的最后一秒（23:59:59）
                if now.hour == 23 and now.minute == 59 and now.second == 59:
                    self.root.after(0, self.reset_count)
        
        date_check_thread = threading.Thread(target=check_date_periodically)
        date_check_thread.daemon = True
        date_check_thread.start()
        
if __name__ == "__main__":
    root = tk.Tk()
    app = MouseCounterApp(root)
    root.mainloop()