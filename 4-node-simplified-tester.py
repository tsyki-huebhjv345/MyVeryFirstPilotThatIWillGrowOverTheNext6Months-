import matplotlib.pyplot as plt
from qiskit.quantum_info import Statevector, Operator
import networkx as nx



nody = ["Main_Hub", "North_Cell", "South_Cell", "Backup_Cell"]#lista nodow

wiersz_0 = [0, 1, 1, 0]#lista polaczen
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

#classa kable

class Kable: #szablon dla kazdego przewodu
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
            return #nic nie zwraca, tylko updates temperature samego kabla. koniec.
        #jezeli kabel wlaczony
        #ciepło Joule'a (I^2 * R) minus chlodzenie przez zimne powietrze
        podgrzewanie = 0.002 * (current_amps ** 2) * self.opor #0.002 dla prawdopodobienstwa wynikow przy obliczeniach
        ochladzanie = 0.15 * (self.temperature - ambient_temp)
        self.temperature += podgrzewanie - ochladzanie #okreslenie nowej temperatury!

    def is_overheated(self):#bool, typing
        return self.temperature > self.limit_temp #zwraca true czy false

kable = []#pusta lista
for i in range(4): #stworzenie macierzy
    for j in range(i + 1, 4):  #sprawdzamy tylko gorny trojkat macierzy, zeby nie dublowac kabli
        if przewody[i][j] == 1: #sprawdza czy polaczenie istnieje
            dlugosc = dlugosc_przewodow[(i, j)] #bierzemy dlugosc przewodow z wczesnie zaznaczonej tabeli
            nowy_kabel = Kable(nody[i], nody[j], dlugosc) #uzywamy szablona z klassu kable
            kable.append(nowy_kabel) #wrzycamy nowy kabel do listy

print("Utworzono kabli:", len(kable))
for k in kable:
    print(f"Kabel {k.start_node} <-> {k.end_node} | Dlugosc: {k.length_km} km | Temp poczatkowa: {k.temperature}°C")

#warstwa danych, wyswietlania

historia_temp = {f"{k.start_node}-{k.end_node}": [] for k in kable} #notatka dla prawego wykresu, dajemy kabla i stwarzamy pusta liste do kazdego z pieciu.
for t in range(6): #6 czasowych predzialow
    for k in kable: #kadzy kabel zostaje updated razem
        k.update_temp(current_amps=180.0) #nadajemy 180 amper do kazdego z kabli
        if k.is_overheated():
            k.is_on = False #jesli przekraczamy limit, to temperatura zaczyna padac i nie rosnie
        historia_temp[f"{k.start_node}-{k.end_node}"].append(k.temperature) #zapis wyniku

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5)) #dzielimy okno na 2 grafy

#lewy wykres - graf 4 węzlow
G = nx.DiGraph()#tworzymy directed graph
for k in kable:
    G.add_edge(k.start_node, k.end_node, label=f"{k.temperature:.0f}C\n({'ON' if k.is_on else 'OFF'})")#.0f - bez liczb dziesetnych; zapisujemy labels!
pos = nx.spring_layout(G, seed=42) #losujemy pozycji nodow na grafie G, seed - zapamietanie pozycji na zawsze
kolory_kabli = ["green" if k.is_on else "red" for k in kable]

#pos - wspolrzedne nodow, ax=ax1 = rysujemy tylko w lewej czesci, with_labels=True - nazwa kazdego noda widoczna, ze strzalkami
nx.draw(G, pos, ax=ax1, with_labels=True, node_color="lightblue", node_size=1800, edge_color=kolory_kabli, width=3, arrows=True)
#potrzebne te same wspolrzedne nodow, edge_labels=nx.get_edge_attributes(G, "label") - z wczsniej stworzonej listy label bierzemy liczby ije wypisujemy
nx.draw_networkx_edge_labels(G, pos, edge_labels=nx.get_edge_attributes(G, "label"), ax=ax1)
ax1.set_title("Siec 4 wezlow (przeplyw i stan kabli)")

#prawy wykres - temperatura w czasie
for nazwa, temps in historia_temp.items(): #z dictionary historia_temp bierzemy nazwy i zapisane pod nich temperatury, range(6) - mierzymy temperature 6 razy OX;
    # temps - OY, marker = o - kropka nad kazdym mierzeniem
    ax2.plot(range(6), temps, marker="o", label=nazwa)
ax2.axhline(80.0, color="red", linestyle="--", label="Limit 80°C")#robimy limit 80
ax2.set_title("Temperatura kabli w czasie")
ax2.set_xlabel("Krok czasu (t)")
ax2.set_ylabel("Temperatura (C)")
ax2.legend() #wszystkie labels z fora i limit wypisujemy nie przy kazdej kropce, a w legendzie karty

plt.tight_layout()#zeby elementy nie nakladaly sie jeden na drugiego i nie przekraczaly granic okna
plt.show()

