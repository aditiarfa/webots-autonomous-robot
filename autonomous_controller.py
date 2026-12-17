
from controller import Robot

robot = Robot()
timestep = 32

# ========================================
# 1. INISIALISASI MOTOR
# ========================================
wheel1 = robot.getDevice("wheel1")
wheel2 = robot.getDevice("wheel2")
wheel3 = robot.getDevice("wheel3")
wheel4 = robot.getDevice("wheel4")

wheels = [wheel1, wheel2, wheel3, wheel4]

for wheel in wheels:
    wheel.setPosition(float("inf"))
    wheel.setVelocity(0)


# ========================================
# 2. INISIALISASI 14 SENSOR
# ========================================
nama_sensor = [
    "distance_sensor_depan",
    "distance_sensor_depan_kiri",
    "distance_sensor_depan_kanan",
    "distance_sensor_belakang",
    "distance_sensor_belakang_kiri",
    "distance_sensor_belakang_kanan",
    "distance_sensor_roda_depan_kiri",
    "distance_sensor_roda_depan_kanan",
    "distance_sensor_roda_belakang_kiri",
    "distance_sensor_roda_belakang_kanan",
    "distance_sensor_depan_kanan(1)",
    "distance_sensor_depan_kanan(2)",
    "distance_sensor_depan_kiri(1)",
    "distance_sensor_depan_kiri(2)"
]

sensor = []

for nama in nama_sensor:
    alat = robot.getDevice(nama)
    alat.enable(timestep)
    sensor.append(alat)


# ========================================
# 3. PENGATURAN
# ========================================
KECEPATAN_MAJU = 7.0
KECEPATAN_BELOK = 5.0

BATAS_OBSTACLE = 800

# Durasi belok sekitar 0,8 detik
DURASI_BELOK = round(550 / timestep)


# ========================================
# 4. STATUS ROBOT
# ========================================
keadaan = "MAJU"
arah = "kiri"
langkah = 0
state_sebelumnya = ""


# ========================================
# 5. FUNGSI GERAK
# ========================================
def berhenti():
    for roda in wheels:
        roda.setVelocity(0)


def maju():
    for roda in wheels:
        roda.setVelocity(KECEPATAN_MAJU)


def belok_kiri():
    wheel1.setVelocity(KECEPATAN_BELOK)
    wheel2.setVelocity(-KECEPATAN_BELOK)
    wheel3.setVelocity(KECEPATAN_BELOK)
    wheel4.setVelocity(-KECEPATAN_BELOK)


def belok_kanan():
    wheel1.setVelocity(-KECEPATAN_BELOK)
    wheel2.setVelocity(KECEPATAN_BELOK)
    wheel3.setVelocity(-KECEPATAN_BELOK)
    wheel4.setVelocity(KECEPATAN_BELOK)


def belok_ke(arah_belok):
    if arah_belok == "kiri":
        belok_kiri()
    else:
        belok_kanan()


def pilih_arah(kiri, kanan):
    # Nilai lebih besar dianggap menunjukkan ruang
    # yang lebih terbuka.
    if kiri >= kanan:
        return "kiri"
    else:
        return "kanan"


# ========================================
# 6. PROGRAM UTAMA
# ========================================
while robot.step(timestep) != -1:

    # Baca seluruh sensor
    nilai = [alat.getValue() for alat in sensor]

    # Sensor depan utama
    depan = nilai[0]
    depan_kiri = nilai[1]
    depan_kanan = nilai[2]

    # Sensor belakang
    belakang = nilai[3]
    belakang_kiri = nilai[4]
    belakang_kanan = nilai[5]

    # Sensor roda depan
    roda_depan_kiri = nilai[6]
    roda_depan_kanan = nilai[7]

    # Sensor roda belakang
    roda_belakang_kiri = nilai[8]
    roda_belakang_kanan = nilai[9]

    # Empat sensor depan tambahan
    depan_kanan_1 = nilai[10]
    depan_kanan_2 = nilai[11]
    depan_kiri_1 = nilai[12]
    depan_kiri_2 = nilai[13]

    # ====================================
    # 7. DETEKSI JALUR DEPAN
    # ====================================
    jalur_depan = min(
        depan,
        depan_kiri,
        depan_kanan,
        roda_depan_kiri,
        roda_depan_kanan,
        depan_kanan_1,
        depan_kanan_2,
        depan_kiri_1,
        depan_kiri_2
    )

    # ====================================
    # 8. DEBUG NILAI SENSOR
    # ====================================
    print(
        "Depan:", round(depan),
        "| Depan kiri:", round(depan_kiri),
        "| Depan kanan:", round(depan_kanan),
        "| Roda kiri:", round(roda_depan_kiri),
        "| Roda kanan:", round(roda_depan_kanan),
        "| Kanan 1:", round(depan_kanan_1),
        "| Kanan 2:", round(depan_kanan_2),
        "| Kiri 1:", round(depan_kiri_1),
        "| Kiri 2:", round(depan_kiri_2)
    )

    # ====================================
    # 9. OUTPUT SAAT STATE BERUBAH
    # ====================================
    if keadaan != state_sebelumnya:
        print(
            "\nSTATE:", keadaan,
            "| Arah:", arah,
            "| Depan:", round(depan),
            "| Depan kiri:", round(depan_kiri),
            "| Depan kanan:", round(depan_kanan),
            "| Roda depan kiri:", round(roda_depan_kiri),
            "| Roda depan kanan:", round(roda_depan_kanan),
            "| Kanan 1:", round(depan_kanan_1),
            "| Kanan 2:", round(depan_kanan_2),
            "| Kiri 1:", round(depan_kiri_1),
            "| Kiri 2:", round(depan_kiri_2)
        )

        state_sebelumnya = keadaan

    # ====================================
    # 10. STATUS MAJU
    # ====================================
    if keadaan == "MAJU":

        if jalur_depan < BATAS_OBSTACLE:
            berhenti()

            # Bandingkan sensor di sisi kiri
            # dan kanan, termasuk sensor tambahan.
            kondisi_kiri = min(
                depan_kiri,
                roda_depan_kiri,
                depan_kiri_1,
                depan_kiri_2
            )

            kondisi_kanan = min(
                depan_kanan,
                roda_depan_kanan,
                depan_kanan_1,
                depan_kanan_2
            )

            arah = pilih_arah(
                kondisi_kiri,
                kondisi_kanan
            )

            langkah = 0
            keadaan = "BELOK"

            print("Obstacle terdeteksi!")
            print("Robot memilih belok:", arah)
            print("Nilai sisi kiri:", round(kondisi_kiri))
            print("Nilai sisi kanan:", round(kondisi_kanan))

        else:
            maju()

    # ====================================
    # 11. STATUS BELOK
    # ====================================
    elif keadaan == "BELOK":

        if langkah < DURASI_BELOK:
            belok_ke(arah)
            langkah += 1

        else:
            berhenti()
            langkah = 0
            keadaan = "MAJU"

            print("Belok selesai. Robot lanjut maju.")


# ========================================
# 12. BERHENTI SAAT SIMULASI SELESAI
# ========================================
berhenti()
