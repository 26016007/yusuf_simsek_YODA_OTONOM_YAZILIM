"""Webots ana controller'i.

Bu ilk adimda robotu baslatir ve simulasyonu ayakta tutar.
Serit takibi, tabela tanima ve engel kacma modulleri sonraki
adimlarda buraya baglanacak.
"""
from controller import Robot

from ayarlar import ZAMAN_ADIMI


def main():
    robot = Robot()
    print("robotaksi basladi, zaman adimi:", ZAMAN_ADIMI)

    while robot.step(ZAMAN_ADIMI) != -1:
        pass

    print("simulasyon kapandi")


if __name__ == "__main__":
    main()
