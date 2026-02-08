from flask import Flask, render_template, request, session, redirect, url_for

app = Flask(__name__)
app.secret_key = "supersecretkey"

# =====================================
# BASIS PENGETAHUAN
# =====================================
rules = [
    {
        "kerusakan": "Internet Tidak Terhubung",
        "gejala": [
            "Lampu modem mati",
            "Tidak ada sinyal WiFi",
            "Gateway tidak terhubung",
            "Kabel LAN rusak",
            "Modem tidak mendapat daya",
            "Tidak ada koneksi di semua perangkat",
            "Tidak ada IP address",
            "Tidak bisa ping ke router",
            "Modem baru dipasang tapi belum nyala"
        ],
        "penyebab": "Modem atau kabel listrik bermasalah",
        "solusi": [
            "Periksa kabel listrik modem",
            "Cek adaptor modem",
            "Gunakan stop kontak lain",
            "Restart modem",
            "Periksa kabel LAN",
            "Hubungi teknisi jika tetap mati"
        ]
    },
    {
        "kerusakan": "Internet Lambat",
        "gejala": [
            "Browsing sangat lambat",
            "Video sering buffering",
            "Website sering timeout",
            "Akses lambat saat jam kerja",
            "Ping tinggi",
            "Download/upload lambat",
            "Sering disconnect sebentar",
            "Banyak device tersambung di WiFi"
        ],
        "penyebab": "Bandwidth penuh atau jaringan sibuk",
        "solusi": [
            "Batasi jumlah pengguna WiFi",
            "Matikan perangkat yang tidak digunakan",
            "Restart router",
            "Upgrade paket internet",
            "Hubungi provider"
        ]
    },
    {
        "kerusakan": "WiFi Tidak Stabil",
        "gejala": [
            "Sinyal WiFi lemah",
            "WiFi sering hilang",
            "Hanya bisa dekat router",
            "Tidak bisa konek banyak device",
            "Router panas",
            "Router sering restart",
            "Jarak perangkat terlalu jauh",
            "Tembok tebal menghalangi sinyal"
        ],
        "penyebab": "Router bermasalah atau lokasi tidak optimal",
        "solusi": [
            "Pindahkan router ke tengah ruangan",
            "Gunakan WiFi repeater",
            "Hindari tembok tebal",
            "Update firmware router",
            "Ganti router lama"
        ]
    },
    {
        "kerusakan": "Masalah IP / DNS",
        "gejala": [
            "DNS error",
            "IP address tidak didapat",
            "Konflik IP",
            "Ping tidak stabil",
            "Tidak bisa akses website tertentu",
            "Login ke jaringan gagal",
            "Perangkat sering reconnect",
            "Menggunakan IP statis tapi gagal koneksi"
        ],
        "penyebab": "Konfigurasi jaringan salah",
        "solusi": [
            "Restart perangkat",
            "Atur IP otomatis (DHCP)",
            "Ganti DNS ke 8.8.8.8 atau 1.1.1.1",
            "Flush DNS",
            "Reset network"
        ]
    },
    {
        "kerusakan": "Kerusakan Router",
        "gejala": [
            "Router sering restart",
            "Router panas",
            "Lampu LOS merah",
            "Kabel LAN rusak",
            "Internet tidak stabil",
            "Beberapa port LAN tidak bekerja",
            "Firmware lama",
            "Router sudah tua"
        ],
        "penyebab": "Router bermasalah atau sudah tua",
        "solusi": [
            "Matikan router sementara",
            "Bersihkan debu",
            "Ganti kabel LAN",
            "Reset router",
            "Update firmware router",
            "Ganti router baru jika perlu"
        ]
    }
]

# =====================================
# ROUTING BACKWARD CHAINING
# =====================================
@app.route('/diagnosa', methods=['GET', 'POST'])
def diagnosa():
    if 'current_rule' not in session:
        session['current_rule'] = 0
        session['current_gejala'] = 0
        session['jawaban'] = {}

    current_rule = session['current_rule']
    current_gejala = session['current_gejala']
    jawaban = session['jawaban']

    # POST: simpan jawaban user
    if request.method == 'POST':
        answer = request.form.get('answer')
        rule_key = f"rule_{current_rule}"
        if rule_key not in jawaban:
            jawaban[rule_key] = []
        jawaban[rule_key].append(answer == 'yes')
        session['jawaban'] = jawaban

        # Lanjut ke gejala berikutnya
        session['current_gejala'] += 1
        return redirect(url_for('diagnosa'))

    # Cek apakah semua gejala rule saat ini habis
    if current_rule < len(rules):
        rule = rules[current_rule]
        if current_gejala >= len(rule['gejala']):
            # Pindah ke rule berikutnya
            session['current_rule'] += 1
            session['current_gejala'] = 0
            return redirect(url_for('diagnosa'))

        # Tampilkan gejala saat ini
        gejala = rule['gejala'][current_gejala]
        return render_template('diagnosa.html', gejala=gejala, hasil=None, kemungkinan=None)

    # Jika semua rule habis, hitung kemungkinan
    kemungkinan = []
    for i, r in enumerate(rules):
        rule_key = f"rule_{i}"
        jawaban_rule = jawaban.get(rule_key, [])
        total = len(r['gejala'])
        cocok = sum(1 for j in jawaban_rule if j)
        if cocok == total:
            # Semua gejala cocok → hasil pasti
            hasil = {
                "kerusakan": r['kerusakan'],
                "penyebab": r['penyebab'],
                "solusi": r['solusi']
            }
            session.clear()
            return render_template('diagnosa.html', gejala=None, hasil=hasil, kemungkinan=None)
        elif cocok > 0:
            # Ada beberapa gejala cocok → kemungkinan
            persen = int((cocok / total) * 100)
            kemungkinan.append({
                "kerusakan": r['kerusakan'],
                "persentase": persen,
                "solusi": r['solusi']
            })

    # Tidak ada rule 100%, tampilkan kemungkinan
    session.clear()
    return render_template('diagnosa.html', gejala=None, hasil=None, kemungkinan=kemungkinan)

# =====================================
# HALAMAN LAIN
# =====================================
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/basis-pengetahuan')
def basis():
    return render_template('basis.html', rules=rules)

@app.route('/tentang')
def tentang():
    return render_template('tentang.html')


# =====================================
# RUN SERVER
# =====================================
if __name__ == '__main__':
    app.run(debug=True)
