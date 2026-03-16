import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from scapy.all import sniff, wrpcap, get_if_list
from scapy.layers.inet import TCP, UDP
import winreg
import threading
import os
import datetime

def get_friendly_interfaces():
    """返回 dict: {描述名 (接口名): 接口名}"""
    interface_map = {}
    try:
        # 注册表路径
        reg_path = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e972-e325-11ce-bfc1-08002be10318}"

        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path) as base:
            for i in range(1000):
                try:
                    subkey_name = winreg.EnumKey(base, i)
                    with winreg.OpenKey(base, subkey_name) as subkey:
                        try:
                            name = winreg.QueryValueEx(subkey, "DriverDesc")[0]
                            net_cfg = winreg.QueryValueEx(subkey, "NetCfgInstanceId")[0]
                            device_path = f"\\Device\\NPF_{{{net_cfg}}}"
                            if device_path in get_if_list():
                                label = f"{name} ({device_path})"
                                interface_map[label] = device_path
                        except FileNotFoundError:
                            continue
                except OSError:
                    break
    except Exception as e:
        print(f"获取友好网卡描述失败: {e}")
        return {}

    return interface_map


class YouTubeMonitorApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("YouTube QUIC 抓包监控")
        self.root.geometry("800x600")

        self.monitoring = False
        self.capture_thread = None
        self.current_capture_file = None

        self.interface_map = get_friendly_interfaces()
        self.selected_iface = tk.StringVar()

        self.create_widgets()
        self.ensure_capture_folder()

    def create_widgets(self):
        label = tk.Label(self.root, text="请选择网卡接口：")
        label.pack(pady=5)

        self.iface_combo = ttk.Combobox(self.root, textvariable=self.selected_iface, width=80)
        self.iface_combo['values'] = list(self.interface_map.keys())
        if self.interface_map:
            self.iface_combo.current(0)
        self.iface_combo.pack(pady=5)

        self.start_button = tk.Button(self.root, text="开始监控", command=self.toggle_monitoring)
        self.start_button.pack(pady=10)

        self.status_label = tk.Label(self.root, text="状态：未监控")
        self.status_label.pack(pady=5)

        self.log_box = scrolledtext.ScrolledText(self.root, height=25)
        self.log_box.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

    def ensure_capture_folder(self):
        if not os.path.exists("captures"):
            os.makedirs("captures")

    def log(self, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_box.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_box.see(tk.END)

    def packet_callback(self, pkt):
        if not self.monitoring:
            return

        try:
            if pkt.haslayer(UDP) or pkt.haslayer(TCP):
                summary = pkt.summary()
                if any(domain in summary for domain in ['youtube.com', 'googlevideo.com', 'ytimg.com']):
                    if not self.current_capture_file:
                        filename = datetime.datetime.now().strftime("captures/youtube_%Y%m%d_%H%M%S.pcap")
                        self.current_capture_file = filename
                    wrpcap(self.current_capture_file, pkt, append=True)
                    self.log(f"抓到包: {summary}")
        except Exception as e:
            self.log(f"包处理出错: {e}")

    def start_sniffing(self):
        label = self.selected_iface.get()
        iface = self.interface_map.get(label)
        if not iface:
            self.log("错误：未选择有效网卡")
            return
        self.log(f"开始抓包，网卡：{label}")
        try:
            sniff(
                iface=iface,
                filter="udp or tcp",
                prn=self.packet_callback,
                store=False
            )
        except Exception as e:
            self.log(f"抓包失败：{e}")

    def toggle_monitoring(self):
        if not self.monitoring:
            if not self.selected_iface.get():
                messagebox.showwarning("警告", "请选择一个有效的网络接口")
                return
            self.monitoring = True
            self.start_button.config(text="停止监控")
            self.status_label.config(text="状态：正在监控")
            self.current_capture_file = None
            self.capture_thread = threading.Thread(target=self.start_sniffing, daemon=True)
            self.capture_thread.start()
            self.log("监控已启动")
        else:
            self.monitoring = False
            self.start_button.config(text="开始监控")
            self.status_label.config(text="状态：未监控")
            self.log("监控已停止")

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = YouTubeMonitorApp()
    app.run()
