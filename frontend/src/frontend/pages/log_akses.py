import streamlit as st
import pandas as pd
import requests
import io
import json

from urllib.parse import quote
from frontend.api.client import request
from config import FASTAPI_URL


def format_value(value):
    if value is None:
        return "-"

    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)

    if isinstance(value, bool):
        return "Ya" if value else "Tidak"

    return str(value)


def tampilkan_foto(judul, data_path):
    st.subheader(judul)

    if not data_path:
        st.info(f"Tidak ada {judul.lower()}.")
        return

    paths = [data_path] if isinstance(data_path, str) else data_path

    if not isinstance(paths, list):
        st.warning("Format path foto tidak valid.")
        return

    paths = [p for p in paths if isinstance(p, str) and p.strip()]

    if not paths:
        st.info(f"Tidak ada {judul.lower()}.")
        return

    cols = st.columns(min(len(paths), 2))

    for i, path in enumerate(paths):
        encoded_path = quote(path.lstrip("/"), safe="")
        image_url = f"{FASTAPI_URL.rstrip('/')}/logs/storage/{encoded_path}"

        with cols[i % len(cols)]:
            st.caption(f"{judul} {i + 1}")

            try:
                response = requests.get(
                    image_url,
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=20
                )
                response.raise_for_status()
                st.image(response.content, use_container_width=True)

            except requests.exceptions.RequestException as e:
                st.error(f"Gagal mengambil foto: {e}")


st.title("Log Akses")
token = st.session_state.token

col1, col2 = st.columns([3, 1])

with col1:
    search = st.text_input("Cari nama pekerja / RFID")

with col2:
    limit = st.selectbox("Data per halaman", [5, 10, 20, 50], index=1)

if "log_offset" not in st.session_state:
    st.session_state.log_offset = 0

if "selected_log" not in st.session_state:
    st.session_state.selected_log = None

if "aksi_log" not in st.session_state:
    st.session_state.aksi_log = None


try:
    logs = request(
        "GET",
        "/logs/",
        token=token,
        params={
            "offset": st.session_state.log_offset,
            "limit": limit,
            "search": search or None
        }
    )

    st.subheader(f"Data Log ({len(logs)})")

    if logs:
        df = pd.DataFrame(logs)

        # EXPORT
        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                "Export CSV",
                data=df.to_csv(index=False),
                file_name="log_akses.csv",
                mime="text/csv"
            )

        with col2:
            output = io.BytesIO()

            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                df.to_excel(
                    writer,
                    index=False,
                    sheet_name="Log Akses"
                )

            st.download_button(
                "Export Excel",
                data=output.getvalue(),
                file_name="log_akses.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        st.divider()

        # SEMUA KOLOM DARI API
        fields = list(df.columns)

        # HEADER TABEL
        header = st.columns([2] * len(fields) + [3])

        for i, field in enumerate(fields):
            header[i].markdown(f"**{field}**")

        header[-1].markdown("**Aksi**")

        st.divider()

        # DATA TABEL
        for log in logs:
            row = st.columns([2] * len(fields) + [3])

            for i, field in enumerate(fields):
                with row[i]:
                    st.write(format_value(log.get(field)))

            with row[-1]:
                id_log = log["id"]

                if st.button("Detail", key=f"detail_{id_log}"):
                    st.session_state.selected_log = log
                    st.session_state.aksi_log = "detail"
                    st.rerun()

                if st.button("Edit", key=f"edit_{id_log}"):
                    st.session_state.selected_log = log
                    st.session_state.aksi_log = "edit"
                    st.rerun()

                if st.button("Hapus", key=f"delete_{id_log}"):
                    st.session_state.selected_log = log
                    st.session_state.aksi_log = "delete"
                    st.rerun()

            st.divider()

        # PAGINATION
        col1, col2 = st.columns(2)

        with col1:
            if st.button(
                "Previous",
                disabled=st.session_state.log_offset == 0
            ):
                st.session_state.log_offset = max(
                    0, st.session_state.log_offset - limit
                )
                st.rerun()

        with col2:
            if st.button("Next", disabled=len(logs) < limit):
                st.session_state.log_offset += limit
                st.rerun()

    else:
        st.info("Tidak ada log akses.")

except Exception as e:
    st.error(f"Gagal mengambil log: {e}")


# DETAIL / EDIT / DELETE
selected = st.session_state.selected_log
aksi = st.session_state.aksi_log

if selected and aksi:
    st.divider()

    if aksi == "detail":
        st.subheader("Detail Log")
        st.json(selected)

        tampilkan_foto(
            "Foto Raw",
            selected.get("path_gambar_raw")
        )

        tampilkan_foto(
            "Foto Hasil Deteksi",
            selected.get("path_gambar_terdeteksi")
        )

    elif aksi == "edit":
        st.subheader("Edit Log")

        with st.form(f"update_log_{selected['id']}"):
            uid = st.text_input(
                "RFID UID",
                value=selected["uid_rfid"]
            )

            nama = st.text_input(
                "Nama Pekerja",
                value=selected["nama_pekerja"]
            )

            keputusan = st.checkbox(
                "Akses diterima",
                value=selected["keputusan_akses"]
            )

            if st.form_submit_button("Update"):
                try:
                    request(
                        "PATCH",
                        f"/logs/{selected['id']}",
                        token=token,
                        json={
                            "uid_rfid": uid,
                            "nama_pekerja": nama,
                            "keputusan_akses": keputusan
                        }
                    )

                    st.success("Log berhasil diperbarui")
                    st.session_state.selected_log = None
                    st.session_state.aksi_log = None
                    st.rerun()

                except Exception as e:
                    st.error(f"Gagal edit log: {e}")

    elif aksi == "delete":
        st.subheader("Hapus Log")

        st.warning(
            f"Yakin ingin menghapus log {selected['nama_pekerja']}?"
        )

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Ya, Hapus", type="primary"):
                try:
                    request(
                        "DELETE",
                        f"/logs/{selected['id']}",
                        token=token
                    )

                    st.success("Log berhasil dihapus")
                    st.session_state.selected_log = None
                    st.session_state.aksi_log = None
                    st.rerun()

                except Exception as e:
                    st.error(f"Gagal hapus log: {e}")

        with col2:
            if st.button("Batal"):
                st.session_state.selected_log = None
                st.session_state.aksi_log = None
                st.rerun()