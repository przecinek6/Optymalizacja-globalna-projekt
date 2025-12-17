import random
import math

class Miasto:

    def __init__(self, nazwa, x, y):
        self.nazwa = nazwa
        self.x = x
        self.y = y

    def odleglosc(self, x, y):
        return math.sqrt((self.x - x) ** 2 + (self.y - y) ** 2)

    def __repr__(self):
        return f"{self.nazwa}({self.x}, {self.y})"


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


def oblicz_delta_e_swap(trasa, i, j):
    n = len(trasa)
    if i == j:
        return 0.0

    # Upewnij się, że i < j
    if i > j:
        i, j = j, i

    # Miasta sąsiadujące z i i j
    prev_i = (i - 1) % n
    next_i = (i + 1) % n
    prev_j = (j - 1) % n
    next_j = (j + 1) % n

    # Koszt przed zamianą
    koszt_przed = 0.0
    koszt_po = 0.0

    if abs(i - j) == 1 or (i == 0 and j == n - 1):  # Sąsiadujące miasta
        # Trzy krawędzie się zmieniają
        koszt_przed += trasa[prev_i].odleglosc(trasa[i].x, trasa[i].y)
        koszt_przed += trasa[i].odleglosc(trasa[j].x, trasa[j].y)
        koszt_przed += trasa[j].odleglosc(trasa[next_j].x, trasa[next_j].y)

        koszt_po += trasa[prev_i].odleglosc(trasa[j].x, trasa[j].y)
        koszt_po += trasa[j].odleglosc(trasa[i].x, trasa[i].y)
        koszt_po += trasa[i].odleglosc(trasa[next_j].x, trasa[next_j].y)
    else:  # Niesąsiadujące miasta
        # Cztery krawędzie się zmieniają
        koszt_przed += trasa[prev_i].odleglosc(trasa[i].x, trasa[i].y)
        koszt_przed += trasa[i].odleglosc(trasa[next_i].x, trasa[next_i].y)
        koszt_przed += trasa[prev_j].odleglosc(trasa[j].x, trasa[j].y)
        koszt_przed += trasa[j].odleglosc(trasa[next_j].x, trasa[next_j].y)

        koszt_po += trasa[prev_i].odleglosc(trasa[j].x, trasa[j].y)
        koszt_po += trasa[j].odleglosc(trasa[next_i].x, trasa[next_i].y)
        koszt_po += trasa[prev_j].odleglosc(trasa[i].x, trasa[i].y)
        koszt_po += trasa[i].odleglosc(trasa[next_j].x, trasa[next_j].y)

    return koszt_po - koszt_przed


def oblicz_delta_e_2opt(trasa, i, j):
    """
    Oblicza różnicę kosztu lokalnie dla operacji 2-OPT.
    Znacznie szybsze niż obliczanie kosztu całej trasy.
    """
    n = len(trasa)
    if i >= j:
        return 0.0

    # Dla 2-opt usuwamy dwie krawędzie i dodajemy dwie nowe
    # Usuwamy: (i, i+1) i (j, j+1)
    # Dodajemy: (i, j) i (i+1, j+1)

    next_i = (i + 1) % n
    next_j = (j + 1) % n

    koszt_przed = (trasa[i].odleglosc(trasa[next_i].x, trasa[next_i].y) +
                   trasa[j].odleglosc(trasa[next_j].x, trasa[next_j].y))

    koszt_po = (trasa[i].odleglosc(trasa[j].x, trasa[j].y) +
                trasa[next_i].odleglosc(trasa[next_j].x, trasa[next_j].y))

    return koszt_po - koszt_przed


def oblicz_temperature_poczatkowa(miasta, liczba_prob=1000, prawdopodobienstwo=0.8):
    delta_e_lista = []

    # Stwórz JEDNĄ początkową trasę (A)
    trasa_podstawowa = miasta[:]
    random.shuffle(trasa_podstawowa)

    # Generuj sąsiadów TEJ SAMEJ trasy i zbieraj różnice kosztów
    # A → (A'), A → (A''), A → (A''') itd.
    # NIE: A → B → C → D → E ...
    for _ in range(liczba_prob):
        # Losowo wybierz operator: SWAP lub 2-OPT
        if random.random() < 0.1:
            # Użyj operatora SWAP
            i, j = random.sample(range(len(trasa_podstawowa)), 2)
            delta_e = oblicz_delta_e_swap(trasa_podstawowa, i, j)
        else:
            # Użyj operatora 2-OPT
            i, j = sorted(random.sample(range(len(trasa_podstawowa)), 2))
            if i < j:  # Upewnij się, że to sensowny zakres
                delta_e = oblicz_delta_e_2opt(trasa_podstawowa, i, j)
            else:
                continue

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

    # Licznik iteracji bez poprawy (dla warunku zakończenia)
    iteracje_bez_poprawy = 0
    max_iteracji_bez_poprawy = 1000

    # Licznik całkowitych iteracji
    calkowite_iteracje = 0

    print("\n4. Rozpoczynam algorytm symulowanego wyżarzania...")
    print(f"   Temperatura początkowa: {temperatura:.2f}")
    print(f"   Współczynnik chłodzenia (alfa): {alfa}")
    print(f"   Temperatura minimalna: {temperatura_minimalna}")
    print(f"   Iteracje na temperaturę (L): {iteracje_na_temperature}")
    print(f"   Koszt początkowy: {aktualny_koszt:.2f}\n")

    # GŁÓWNA PĘTLA ALGORYTMU
    while temperatura > temperatura_minimalna and iteracje_bez_poprawy < max_iteracji_bez_poprawy:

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
                    iteracje_bez_poprawy = 0  # Reset licznika
                else:
                    iteracje_bez_poprawy += 1
            else:
                iteracje_bez_poprawy += 1

        # Zapisz historię
        historia.append((temperatura, aktualny_koszt, najlepszy_koszt))

        # HARMONOGRAM CHŁODZENIA: T = alfa * T
        temperatura = alfa * temperatura

    print(f"\n   Algorytm zakończony po {calkowite_iteracje} iteracjach.")
    print(f"   Temperatura końcowa: {temperatura:.4f}")
    print(f"   Najlepszy koszt: {najlepszy_koszt:.2f}")

    return najlepsza_trasa, najlepszy_koszt, historia


if __name__ == "__main__":
    miasta = [
        Miasto("Warszawa", 52.2, 21.0),
        Miasto("Kraków", 50.1, 19.9),
        Miasto("Wrocław", 51.1, 17.0),
        Miasto("Poznań", 52.4, 16.9),
        Miasto("Gdańsk", 54.4, 18.6),
        Miasto("Szczecin", 53.4, 14.5),
        Miasto("Lublin", 51.2, 22.6),
        Miasto("Katowice", 50.3, 19.0),
        Miasto("Białystok", 53.1, 23.2),
        Miasto("Olsztyn", 53.8, 20.5)
    ]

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
    temperatura_poczatkowa = oblicz_temperature_poczatkowa(miasta, liczba_prob=1000, prawdopodobienstwo=0.8)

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