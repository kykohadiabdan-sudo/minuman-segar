from flask import Flask, render_template, request, redirect, url_for, session, flash
import pandas as pd

app = Flask(__name__)
app.secret_key = "ganti-dengan-kunci-rahasia-acak"

# Data menu diambil dari project Python asli
menu_minuman = [
    ("Es Teh Manis", 5000),
    ("Lemon Tea", 7000),
    ("Thai Tea", 8000),
    ("Matcha Latte", 12000),
    ("Cokelat Latte", 10000),
    ("Kopi Susu", 12000),
    ("Cappuccino", 10000),
    ("Strawberry Milk", 10000),
    ("Taro Milk", 10000),
    ("Mango Squash", 8000)
]

# Riwayat tersimpan selama server berjalan.
# Untuk penyimpanan permanen setelah server ditutup, nanti bisa ditambah database.
riwayat = []


def rupiah(angka):
    return "Rp {:,}".format(int(angka)).replace(",", ".")


@app.route("/")
def index():
    keranjang = session.get("keranjang", [])
    total = sum(item["subtotal"] for item in keranjang)
    return render_template("index.html", menu=menu_minuman,
                           keranjang=keranjang, total=total, rupiah=rupiah)


@app.route("/tambah", methods=["POST"])
def tambah():
    try:
        pilihan = int(request.form.get("pilihan", ""))
        jumlah = int(request.form.get("jumlah", ""))
        if pilihan < 1 or pilihan > len(menu_minuman):
            flash("Pilihan minuman tidak tersedia.", "error")
            return redirect(url_for("index"))
        if jumlah <= 0:
            flash("Jumlah harus lebih dari 0.", "error")
            return redirect(url_for("index"))
    except ValueError:
        flash("Pilih minuman dan masukkan jumlah dengan benar.", "error")
        return redirect(url_for("index"))

    nama, harga = menu_minuman[pilihan - 1]
    keranjang = session.get("keranjang", [])
    keranjang.append({
        "nama": nama,
        "harga": harga,
        "jumlah": jumlah,
        "subtotal": harga * jumlah
    })
    session["keranjang"] = keranjang
    session.modified = True
    flash(f"{nama} berhasil ditambahkan.", "success")
    return redirect(url_for("index"))


@app.route("/hapus/<int:nomor>", methods=["POST"])
def hapus(nomor):
    keranjang = session.get("keranjang", [])
    if 0 <= nomor < len(keranjang):
        keranjang.pop(nomor)
        session["keranjang"] = keranjang
        session.modified = True
    return redirect(url_for("index"))


@app.route("/checkout", methods=["POST"])
def checkout():
    keranjang = session.get("keranjang", [])
    nama_pelanggan = request.form.get("nama_pelanggan", "").strip()
    try:
        bayar = int(request.form.get("bayar", ""))
    except ValueError:
        flash("Nominal pembayaran harus berupa angka.", "error")
        return redirect(url_for("index"))

    if not nama_pelanggan:
        flash("Nama pelanggan wajib diisi.", "error")
        return redirect(url_for("index"))
    if not keranjang:
        flash("Keranjang masih kosong.", "error")
        return redirect(url_for("index"))

    total = sum(item["subtotal"] for item in keranjang)
    if bayar < total:
        flash("Uang pembayaran belum mencukupi.", "error")
        return redirect(url_for("index"))

    transaksi_baru = {
        "nama_pelanggan": nama_pelanggan,
        "items": keranjang,
        "total": total,
        "bayar": bayar,
        "kembalian": bayar - total
    }
    riwayat.append(transaksi_baru)
    session["keranjang"] = []
    return render_template("struk.html", transaksi=transaksi_baru, rupiah=rupiah)


@app.route("/riwayat")
def ringkasan():
    rows = []
    for transaksi in riwayat:
        for item in transaksi["items"]:
            rows.append({
                "Pelanggan": transaksi["nama_pelanggan"],
                "Nama Minuman": item["nama"],
                "Harga": item["harga"],
                "Jumlah": item["jumlah"],
                "Subtotal": item["subtotal"]
            })
    tabel = pd.DataFrame(rows)
    total_penjualan = int(tabel["Subtotal"].sum()) if not tabel.empty else 0
    return render_template("riwayat.html", tabel=tabel.to_dict("records"),
                           total_penjualan=total_penjualan, rupiah=rupiah)


if __name__ == "__main__":
    app.run(debug=True)
