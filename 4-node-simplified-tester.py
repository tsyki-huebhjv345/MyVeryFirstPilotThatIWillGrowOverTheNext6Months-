import matplotlib.pyplot as plt
from qiskit.quantum_info import Statevector, Operator

nody = ["Main_Hub", "North_Cell", "South_Cell", "Backup_Cell"]#lista

wiersz_0 = [0, 1, 1, 0]#lista
wiersz_1 = [1, 0, 1, 1]
wiersz_2 = [1, 1, 0, 1]
wiersz_3 = [0, 1, 1, 0]

przewody = [wiersz_0, wiersz_1, wiersz_2, wiersz_3]#lista z list

dlugosc_przewodow = {#slownik -- (klucz): zwracana wartosc
    (0, 1): 12.0,
    (0, 2): 8.0,
    (1, 2): 5.0,
    (1, 3): 15.0,
    (2, 3): 10.0
}

print("Nody:", nody)
print("Polaczone pary:", list(dlugosc_przewodow.keys()))

class Kable #szablon dla kazdego przewodu
    def __init__(self, start_node, end_node, length_km, limit_temp=80.0): #innit - inicjalizacja automatyczna, self - samo-stworzenie
        self.start_node = start_node          #nazwa wezla poczatkowego
        self.end_node = end_node              #nazwa wezla koncowego
        self.length_km = length_km            #dlugosc przewodu
        self.opor = 0.05 * length_km          #opor elektryczny
        self.temperature = -5.0               #temperatura poczatkowa
        self.limit_temp = limit_temp          #limit termiczny
        self.is_on = True                     #czy przewod wlaczony (True / False)

    def update_temp(self, current_amps, ambient_temp=-5.0): #metoda update_temp w clasie kable, cos co kabel jest w stanie "wykonywac"
        #w tym przypadku kabel "wykonuje" zmiane temperatur
        if not self.is_on:
            #jesli kabel wylaczony, powoli stygnie do temperatury otoczenia
            self.temperature += 0.3 * (ambient_temp - self.temperature) #Prawo stygnięcia Newtona (k * (T_ambient-T_self))
            return #nic nie zwraca, tylko updates temperature samego kabla.
        #jezeli kabel wlaczony
        #ciepło Joule'a (I^2 * R) minus lekkie chlodzenie przez zimne powietrze
        podgrzewanie = 0.002 * (current_amps ** 2) * self.opor
        ochladzanie = 0.15 * (self.temperature - ambient_temp)
        self.temperature += podgrzewanie - ochladzanie

    def is_overheated(self):
        return self.temperature > self.limit_temp


# 5. TWORZENIE LISTY OBIEKTÓW CABLE NA PODSTAWIE MACIERZY I DŁUGOŚCI
kable = []
for i in range(4):
    for j in range(i + 1, 4):  # sprawdzamy tylko górny trójkąt macierzy, żeby nie dublować kabli
        if przewody[i][j] == 1:
            dlugosc = dlugosc_przewodow[(i, j)]
            nowy_kabel = Cable(nody[i], nody[j], dlugosc)
            kable.append(nowy_kabel)

print("Utworzono kabli:", len(kable))
for k in kable:
    print(f"Kabel {k.start_node} <-> {k.end_node} | Długość: {k.length_km} km | Temp start: {k.temperature}°C")
