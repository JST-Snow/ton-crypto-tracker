import os
import sys
import shutil
import winshell
from win32com.client import Dispatch
import tkinter as tk
from tkinter import messagebox
import requests
import winsound  # Для звукового сигнала

class CryptoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Crypto Tracker Pro")
        self.root.geometry("350x300")
        self.root.configure(bg="#1e1e1e")

        # Начальные значения для отслеживания изменений
        self.last_ton_price = None
        self.alert_threshold = 0.05  # 5% порог для уведомления

        # Интерфейс
        self.setup_ui()
        
        # Проверка установки
        if getattr(sys, 'frozen', False):
            self.install_me()

        # Запуск мониторинга
        self.get_prices()

    def setup_ui(self):
        header = tk.Label(self.root, text="MONITORING LIVE", bg="#1e1e1e", fg="white", font=("Arial", 10, "bold"))
        header.pack(pady=10)

        self.lbl_ton = tk.Label(self.root, font=("Arial", 14, "bold"), bg="#1e1e1e", fg="#0088cc")
        self.lbl_ton.pack(pady=15)

        self.lbl_btc = tk.Label(self.root, font=("Arial", 12), bg="#1e1e1e", fg="#f7931a")
        self.lbl_btc.pack(pady=5)

        self.lbl_eth = tk.Label(self.root, font=("Arial", 12), bg="#1e1e1e", fg="#a391ff")
        self.lbl_eth.pack(pady=5)

    def install_me(self):
        app_dir = os.path.join(os.path.expanduser("~"), "Documents", "CryptoTracker")
        exe_path = sys.executable
        new_exe_path = os.path.join(app_dir, "crypto_tracker.exe")

        if not os.path.exists(app_dir):
            if messagebox.askyesno("Установка", "Создать ярлык на рабочем столе?"):
                os.makedirs(app_dir, exist_ok=True)
                shutil.copy2(exe_path, new_exe_path)
                
                desktop = winshell.desktop()
                shell = Dispatch('WScript.Shell')
                shortcut = shell.CreateShortCut(os.path.join(desktop, "Crypto Tracker.lnk"))
                shortcut.Targetpath = new_exe_path
                shortcut.WorkingDirectory = app_dir
                shortcut.save()
                messagebox.showinfo("Успех", "Приложение готово к работе!")

    def check_alerts(self, current_ton):
        if self.last_ton_price is not None:
            diff = abs(current_ton - self.last_ton_price) / self.last_ton_price
            if diff >= self.alert_threshold:
                direction = "вырос" if current_ton > self.last_ton_price else "упал"
                winsound.Beep(1000, 500)  # Звуковой сигнал
                messagebox.showinfo("Внимание!", f"Курс TON резко {direction}!\nНовая цена: ${current_ton}")
        
        # Обновляем базу для сравнения (можно обновлять раз в час или оставить текущую)
        if self.last_ton_price is None:
            self.last_ton_price = current_ton

    def get_prices(self):
        try:
            url = "https://api.coingecko.com/api/v3/simple/price"
            params = {'ids': 'the-open-network,bitcoin,ethereum', 'vs_currencies': 'usd,rub'}
            data = requests.get(url, params=params).json()
            
            ton_usd = data['the-open-network']['usd']
            ton_rub = data['the-open-network']['rub']
            
            self.lbl_ton.config(text=f"TON: ${ton_usd}\n{ton_rub:,} ₽")
            self.lbl_btc.config(text=f"BTC: ${data['bitcoin']['usd']:,} USD")
            self.lbl_eth.config(text=f"ETH: ${data['ethereum']['usd']:,} USD")
            
            self.check_alerts(ton_usd)
            
            self.root.after(30000, self.get_prices)
        except:
            self.lbl_ton.config(text="Ошибка связи")
            self.root.after(10000, self.get_prices)

if __name__ == "__main__":
    root = tk.Tk()
    app = CryptoApp(root)
    root.mainloop()