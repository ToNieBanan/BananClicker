# BananClicker

Auto clicker na Windows (jeden plik `BananClicker.exe`).

## Jak używać

1. Pobierz `BananClicker.exe` z Releases v1.0 i uruchom.
2. Kliknij **USTAW BIND** i naciśnij klawisz na klawiaturze, np. **Y** albo **F8**.
   Aplikacja pokaże napis, jaki klawisz wybrałeś.
3. Ustaw, co ile ma klikać: suwakiem albo wpisz liczbę sekund i kliknij **Ustaw**
   (od **0,01 s** do **10 s**, np. co 10 sekund albo co 0,01 s).
4. Naciśnij swój bind, żeby włączyć klikanie. Naciśnij jeszcze raz, żeby wyłączyć.
5. Możesz zminimalizować aplikację i przejść do innego okna — bind działa globalnie,
   a status WŁĄCZONY / WYŁĄCZONY widać w aplikacji.

Klika lewym przyciskiem myszy w miejscu kursora.

## Budowanie

GitHub Actions (`.github/workflows/build-exe.yml`) buduje exe PyInstallerem
na `windows-latest` i publikuje do Releases v1.0.

Lokalny test logiki bez GUI:

```
python bananclicker.py --self-test
```
