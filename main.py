import random
import math
import matplotlib.pyplot as plt
import time

class Miasto:

    def __init__(self, nazwa, x, y):
        self.nazwa = nazwa
        self.x = x
        self.y = y

    def odleglosc(self, x, y):
        return math.sqrt((self.x - x) ** 2 + (self.y - y) ** 2)

    def __repr__(self):
        return f"{self.nazwa}({self.x}, {self.y})"


def generuj_miasta(liczba_miast, x_min=-50, x_max=50, y_min=-50, y_max=50):
    """
    Generuje losowe miasta w zadanym zakresie współrzędnych.

    Parametry:
    - liczba_miast: liczba miast do wygenerowania
    - x_min: minimalna wartość współrzędnej X (domyślnie -50)
    - x_max: maksymalna wartość współrzędnej X (domyślnie 50)
    - y_min: minimalna wartość współrzędnej Y (domyślnie -50)
    - y_max: maksymalna wartość współrzędnej Y (domyślnie 50)

    Zwraca:
    - lista obiektów Miasto z losowymi współrzędnymi
    """
    miasta = []
    for i in range(liczba_miast):
        nazwa = f"Miasto_{i+1}"
        x = random.uniform(x_min, x_max)
        y = random.uniform(y_min, y_max)
        miasta.append(Miasto(nazwa, x, y))
    return miasta


def oblicz_koszt_trasy(trasa):
    koszt = 0
    for i in range(len(trasa)):
        miasto_aktualne = trasa[i]
        miasto_nastepne = trasa[(i + 1) % len(trasa)]
        koszt += miasto_aktualne.odleglosc(miasto_nastepne.x, miasto_nastepne.y)
    return koszt


def generuj_sasiednia_trase_swap(trasa):
    """Generuje sąsiednią trasę poprzez zamianę dwóch losowych miast (SWAP)"""
    nowa_trasa = trasa[:]
    i, j = random.sample(range(len(trasa)), 2)
    nowa_trasa[i], nowa_trasa[j] = nowa_trasa[j], nowa_trasa[i]
    return nowa_trasa, i, j


def generuj_sasiednia_trase_2opt(trasa):
    """Generuje sąsiednią trasę poprzez odwrócenie fragmentu trasy (2-OPT)"""
    nowa_trasa = trasa[:]
    n = len(trasa)
    i, j = sorted(random.sample(range(n), 2))
    # Odwróć fragment między i a j (włącznie) - klasyczny 2-opt
    nowa_trasa[i:j+1] = reversed(nowa_trasa[i:j+1])
    return nowa_trasa, i, j



def oblicz_temperature_poczatkowa(trasa_podstawowa, liczba_prob=1000, prawdopodobienstwo=0.8):
    delta_e_lista = []

    # Oblicz koszt trasy podstawowej
    koszt_podstawowy = oblicz_koszt_trasy(trasa_podstawowa)

    # Generuj sąsiadów TEJ SAMEJ trasy i zbieraj różnice kosztów
    # A → (A'), A → (A''), A → (A''') itd.
    # NIE: A → B → C → D → E ...
    for _ in range(liczba_prob):
        # Losowo wybierz operator: SWAP lub 2-OPT
        if random.random() < 0.3:
            # Użyj operatora SWAP
            trasa_sasiada, _, _ = generuj_sasiednia_trase_swap(trasa_podstawowa)
        else:
            # Użyj operatora 2-OPT
            trasa_sasiada, _, _ = generuj_sasiednia_trase_2opt(trasa_podstawowa)

        # Oblicz pełny koszt trasy sąsiada
        koszt_sasiada = oblicz_koszt_trasy(trasa_sasiada)

        # Delta E jako różnica pełnych kosztów
        delta_e = koszt_sasiada - koszt_podstawowy

        # Dodaj do listy tylko jeśli delta E > 0 (pogorszenie rozwiązania)
        if delta_e > 0:
            delta_e_lista.append(delta_e)

        # KLUCZOWE: NIE przechodzimy do nowej trasy!
        # Pozostajemy na trasa_podstawowa i generujemy kolejnych sąsiadów

    # Oblicz średnią delta E
    if len(delta_e_lista) == 0:
        print("Ostrzeżenie: Brak pozytywnych wartości delta E. Używam domyślnej temperatury.")
        return 100.0

    avg_e = sum(delta_e_lista) / len(delta_e_lista)

    temperatura = -avg_e / math.log(prawdopodobienstwo)

    print(f"Liczba pozytywnych delta E: {len(delta_e_lista)}")
    print(f"Średnia delta E: {avg_e:.2f}")
    print(f"Prawdopodobieństwo P: {prawdopodobienstwo}")
    print(f"Temperatura początkowa: {temperatura:.2f}")

    return temperatura


def rysuj_trase(trasa, koszt, tytul, subplot_pozycja=None):
    """
    Rysuje trasę na wykresie.

    Parametry:
    - trasa: lista miast w kolejności odwiedzania
    - koszt: koszt trasy
    - tytul: tytuł wykresu
    - subplot_pozycja: jeśli podane, użyj subplot (np. (1, 2, 1))
    """
    if subplot_pozycja:
        plt.subplot(*subplot_pozycja)

    # Wyciągnij współrzędne
    x_coords = [miasto.x for miasto in trasa]
    y_coords = [miasto.y for miasto in trasa]

    # Dodaj powrót do pierwszego miasta
    x_coords.append(trasa[0].x)
    y_coords.append(trasa[0].y)

    # Rysuj miasta jako punkty
    plt.scatter([m.x for m in trasa], [m.y for m in trasa],
                c='red', s=100, zorder=3, label='Miasta')

    # Rysuj trasę jako linie
    plt.plot(x_coords, y_coords, 'b-', linewidth=1.5, alpha=0.7, zorder=1)

    # Oznacz start (pierwsze miasto)
    plt.scatter([trasa[0].x], [trasa[0].y],
                c='green', s=200, marker='*', zorder=4, label='Start')

    # Dodaj strzałki wskazujące kierunek trasy
    for i in range(len(trasa)):
        x_start = trasa[i].x
        y_start = trasa[i].y
        x_end = trasa[(i + 1) % len(trasa)].x
        y_end = trasa[(i + 1) % len(trasa)].y

        # Oblicz wektor kierunku
        dx = x_end - x_start
        dy = y_end - y_start

        # Umieść strzałkę w środku odcinka
        x_mid = x_start + 0.5 * dx
        y_mid = y_start + 0.5 * dy

        # Rysuj strzałkę
        plt.arrow(x_mid, y_mid, 0.15 * dx, 0.15 * dy,
                 head_width=0.5, head_length=0.5, fc='blue', ec='blue',
                 alpha=0.6, zorder=2, length_includes_head=True)

    plt.title(f'{tytul}\nKoszt: {koszt:.2f}', fontsize=12, fontweight='bold')
    plt.xlabel('Współrzędna X')
    plt.ylabel('Współrzędna Y')
    plt.grid(True, alpha=0.3)
    plt.legend()


def kryterium_metropolisa(delta_e, temperatura):
    """
    Kryterium akceptacji Metropolisa.
    - Jeśli delta_e < 0 (poprawa), zawsze akceptuj
    - Jeśli delta_e > 0 (pogorszenie), akceptuj z prawdopodobieństwem exp(-delta_e / T)
    """
    if delta_e < 0:
        return True
    else:
        prawdopodobienstwo = math.exp(-delta_e / temperatura)
        return random.random() < prawdopodobienstwo


def symulowane_wyzarzanie(trasa_startowa, temperatura_poczatkowa, alfa=0.995, temperatura_minimalna=0.01, iteracje_na_temperature=None):
    """
    Główna funkcja algorytmu symulowanego wyżarzania.

    Parametry:
    - trasa_startowa: początkowa trasa (lista miast)
    - temperatura_poczatkowa: temperatura początkowa (obliczona metodą delta E)
    - alfa: współczynnik chłodzenia (domyślnie 0.995)
    - temperatura_minimalna: minimalna temperatura (warunek zakończenia)
    - iteracje_na_temperature: liczba iteracji na jedną temperaturę (domyślnie 10*n)

    Zwraca:
    - najlepsza_trasa: najlepsza znaleziona trasa
    - najlepszy_koszt: koszt najlepszej trasy
    - historia: lista krotek (temperatura, aktualny_koszt, najlepszy_koszt)
    """

    # Inicjalizacja
    n = len(trasa_startowa)
    if iteracje_na_temperature is None:
        iteracje_na_temperature = 10 * n  # L = 10*n

    # Aktualna trasa (używamy przekazanej trasy startowej)
    aktualna_trasa = trasa_startowa[:]
    aktualny_koszt = oblicz_koszt_trasy(aktualna_trasa)

    # Najlepsza trasa (GLOBAL BEST)
    najlepsza_trasa = aktualna_trasa[:]
    najlepszy_koszt = aktualny_koszt

    # Temperatura początkowa
    temperatura = temperatura_poczatkowa

    # Historia dla wizualizacji
    historia = []

    # Licznik całkowitych iteracji
    calkowite_iteracje = 0

    print("\n4. Rozpoczynam algorytm symulowanego wyżarzania...")
    print(f"   Temperatura początkowa: {temperatura:.2f}")
    print(f"   Współczynnik chłodzenia (alfa): {alfa}")
    print(f"   Temperatura minimalna: {temperatura_minimalna}")
    print(f"   Iteracje na temperaturę (L): {iteracje_na_temperature}")
    print(f"   Koszt początkowy: {aktualny_koszt:.2f}\n")

    # Rozpocznij pomiar czasu
    czas_start = time.time()

    # GŁÓWNA PĘTLA ALGORYTMU
    while temperatura > temperatura_minimalna:

        # Iteracje na jedną temperaturę
        for _ in range(iteracje_na_temperature):
            calkowite_iteracje += 1

            # Generuj sąsiednią trasę (losowo SWAP lub 2-OPT)
            if random.random() < 0.3:  # 30% SWAP, 70% 2-OPT
                nowa_trasa, i, j = generuj_sasiednia_trase_swap(aktualna_trasa)
            else:
                nowa_trasa, i, j = generuj_sasiednia_trase_2opt(aktualna_trasa)

            # Oblicz pełny koszt nowej trasy (bez kumulacji błędu)
            nowy_koszt = oblicz_koszt_trasy(nowa_trasa)

            # Delta E jako różnica pełnych kosztów
            delta_e = nowy_koszt - aktualny_koszt

            # Kryterium akceptacji Metropolisa
            if kryterium_metropolisa(delta_e, temperatura):
                # Akceptuj nowe rozwiązanie
                aktualna_trasa = nowa_trasa
                aktualny_koszt = nowy_koszt

                # Sprawdź, czy to najlepsze rozwiązanie globalne
                if aktualny_koszt < najlepszy_koszt:
                    najlepsza_trasa = aktualna_trasa[:]
                    najlepszy_koszt = aktualny_koszt

        # Zapisz historię
        historia.append((temperatura, aktualny_koszt, najlepszy_koszt))

        # HARMONOGRAM CHŁODZENIA: T = alfa * T
        temperatura = alfa * temperatura

    # Zakończ pomiar czasu
    czas_koniec = time.time()
    czas_wykonania = czas_koniec - czas_start

    print(f"\n   Algorytm zakończony po {calkowite_iteracje} iteracjach.")
    print(f"   Temperatura końcowa: {temperatura:.4f}")
    print(f"   Najlepszy koszt: {najlepszy_koszt:.2f}")
    print(f"   Czas wykonania: {czas_wykonania:.4f} sekund ({czas_wykonania*1000:.2f} ms)")

    return najlepsza_trasa, najlepszy_koszt, historia


if __name__ == "__main__":
    random.seed(10)
    # Wybór sposobu generowania miast
    # Opcja 1: Ręcznie zdefiniowane polskie miasta
    miasta_reczne = [
        Miasto("Warszawa", 52.2297, 21.0122),
        Miasto("Kraków", 50.0647, 19.9450),
        Miasto("Wrocław", 51.1079, 17.0385),
        Miasto("Poznań", 52.4064, 16.9252),
        Miasto("Gdańsk", 54.3520, 18.6466),
        Miasto("Szczecin", 53.4285, 14.5528),
        Miasto("Lublin", 51.2465, 22.5684),
        Miasto("Katowice", 50.2649, 19.0238),
        Miasto("Białystok", 53.1325, 23.1688),
        Miasto("Olsztyn", 53.7784, 20.4801),
        Miasto("Rzeszów", 50.0413, 21.9990),
        Miasto("Kielce", 50.8661, 20.6286),
        Miasto("Opole", 50.6751, 17.9213),
        Miasto("Gorzów Wielkopolski", 52.7368, 15.2288),
        Miasto("Zielona Góra", 51.9356, 15.5062)
    ]

    # Opcja 2: Losowo wygenerowane miasta
    # miasta = generuj_miasta(liczba_miast=10)

    # Wybierz opcję (zmień tutaj):
    miasta = miasta_reczne  # Użyj miasta_reczne lub generuj_miasta(...)

    print("=" * 60)
    print("PROBLEM KOMIWOJAŻERA - SYMULOWANE WYŻARZANIE")
    print("=" * 60)
    print("\n1. Lista miast:")
    for miasto in miasta:
        print(f"   {miasto}")


    print("\n2. Mieszanie listy miast...")
    trasa_startowa = miasta[:]
    random.shuffle(trasa_startowa)
    print("   Wymieszana trasa:")
    for i, miasto in enumerate(trasa_startowa):
        print(f"   {i+1}. {miasto.nazwa}")

    koszt_poczatkowy = oblicz_koszt_trasy(trasa_startowa)
    print(f"\n   Koszt początkowej trasy: {koszt_poczatkowy:.2f}")


    print("\n3. Obliczanie temperatury początkowej metodą delta E...")
    temperatura_poczatkowa = oblicz_temperature_poczatkowa(trasa_startowa, liczba_prob=1000, prawdopodobienstwo=0.8)

    # Uruchom algorytm symulowanego wyżarzania
    najlepsza_trasa, najlepszy_koszt, historia = symulowane_wyzarzanie(
        trasa_startowa=trasa_startowa,
        temperatura_poczatkowa=temperatura_poczatkowa,
        alfa=0.995,  # Współczynnik chłodzenia
        temperatura_minimalna=0.01,
        iteracje_na_temperature=None  # Domyślnie 10*n
    )

    print("\n" + "=" * 60)
    print("WYNIKI KOŃCOWE")
    print("=" * 60)
    print(f"\nKoszt początkowy: {koszt_poczatkowy:.2f}")
    print(f"Najlepszy koszt:  {najlepszy_koszt:.2f}")
    print(f"Poprawa:          {koszt_poczatkowy - najlepszy_koszt:.2f} ({((koszt_poczatkowy - najlepszy_koszt) / koszt_poczatkowy * 100):.1f}%)")

    print("\nNajlepsza znaleziona trasa:")
    for i, miasto in enumerate(najlepsza_trasa):
        print(f"   {i+1}. {miasto.nazwa}")

    # Powrót do pierwszego miasta
    print(f"   {len(najlepsza_trasa)+1}. {najlepsza_trasa[0].nazwa} (powrót)")

    print("\n" + "=" * 60)

    # WIZUALIZACJA WYNIKÓW
    print("\n5. Tworzenie wizualizacji...")

    # Utwórz figurę z trzema wykresami
    plt.figure(figsize=(18, 6))

    # Wykres 1: Trasa początkowa
    rysuj_trase(trasa_startowa, koszt_poczatkowy,
                'Trasa początkowa (przed algorytmem)', (1, 3, 1))

    # Wykres 2: Najlepsza trasa
    rysuj_trase(najlepsza_trasa, najlepszy_koszt,
                'Najlepsza trasa (po algorytmie)', (1, 3, 2))

    # Wykres 3: Zbieżność algorytmu
    plt.subplot(1, 3, 3)

    # Wyciągnij dane z historii
    temperatury = [h[0] for h in historia]
    koszty_aktualne = [h[1] for h in historia]
    koszty_najlepsze = [h[2] for h in historia]
    iteracje = list(range(len(historia)))

    # Rysuj zbieżność
    plt.plot(iteracje, koszty_aktualne, 'b-', alpha=0.5, linewidth=1, label='Aktualny koszt')
    plt.plot(iteracje, koszty_najlepsze, 'r-', linewidth=2, label='Najlepszy koszt')

    plt.title('Zbieżność algorytmu', fontsize=12, fontweight='bold')
    plt.xlabel('Iteracja (zmiana temperatury)')
    plt.ylabel('Koszt trasy')
    plt.grid(True, alpha=0.3)
    plt.legend()

    plt.tight_layout()
    plt.savefig('wyniki_tsp_sa.png', dpi=300, bbox_inches='tight')
    print("   Zapisano wizualizację do pliku: wyniki_tsp_sa.png")
    plt.show()

    print("\n" + "=" * 60)

