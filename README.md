# BananClicker

Auto clicker na Windows (jeden plik `BananClicker.exe`).

![Ikona BananClicker](bananclicker.png)

Ikona aplikacji to szybko klikany kursor myszki z błyskiem kliknięcia
i bananem obok. Jest w plikach `bananclicker.ico` (rozmiary 16–256)
i `bananclicker.png` (1024x1024), generowana programowo skryptem
`make_icon.py`. Exe ma ją podpiętą w PyInstallerze (`--icon`),
a okno aplikacji pokazuje ją na pasku tytułu.

![Podgląd aplikacji](podglad-aplikacji.png)

## Jak używać

1. Pobierz `BananClicker.exe` z Releases v1.0 i uruchom.
2. Kliknij **USTAW BIND** i naciśnij klawisz na klawiaturze, dowolny klawisz, np. **Y**, **F8**, **-** albo klawisz z numpada.
   Aplikacja pokaże napis, jaki klawisz wybrałeś.
3. Ustaw, co ile ma klikać: wpisz dokładnie tyle sekund, ile chcesz
   (np. **0,01**, **2** albo **60**) i kliknij **Ustaw** albo naciśnij Enter.
   Nie ma zakresu od–do.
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
