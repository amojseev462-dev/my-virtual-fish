МОЯ РЫБКА — проект Android APK

В проекте находится Android-версия виртуальной рыбки на Python + Kivy.
Функции: плавание и анимация рыбки, кормление, рост до 8 уровня,
пузырьки, переименование, сброс и автосохранение прогресса.

СБОРКА APK
Сборку рекомендуется выполнять на компьютере с Linux (Ubuntu 22.04/24.04)
или в Linux-среде. Buildozer не собирает APK обычной командой Python.

1. Установите системные зависимости Buildozer и Android SDK/NDK по официальной
   инструкции: https://buildozer.readthedocs.io/en/latest/installation.html
2. В папке проекта выполните:
   buildozer android debug
3. При первой сборке Buildozer загрузит необходимые Android-компоненты.
4. Готовый APK появится в папке bin/.

Для установки на подключённый Android:
   buildozer android debug deploy run

Примечание: исходный Tkinter-файл заменён Android-совместимой реализацией Kivy.
Сохранение хранится в приватной папке приложения Android.

АВТОСБОРКА ЧЕРЕЗ GITHUB (если нет компьютера с Linux)
1. Создайте репозиторий GitHub и загрузите туда всё содержимое этой папки.
2. Откройте вкладку Actions.
3. Выберите workflow "Build Android APK" и нажмите Run workflow.
4. После успешной сборки откройте запуск workflow и скачайте артефакт
   my-fish-debug-apk — внутри будет APK.
