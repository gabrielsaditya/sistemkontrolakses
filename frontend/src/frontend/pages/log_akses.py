
import streamlit as st
import pandas as pd
from frontend.api.client import request
from config import FASTAPI_URL
from urllib.parse import quote
import requests



def tampilkan_foto(judul, data_path):
    st.subheader(judul)

    if not data_path:
        st.info(f"Tidak ada {judul.lower()}.")
        return

    # Path bisa berupa string atau list
    if isinstance(data_path, str):
        paths = [data_path]
    elif isinstance(data_path, list):
        paths = data_path
    else:
        st.warning("Format path foto tidak valid.")
        return

    paths = [p for p in paths if isinstance(p, str) and p.strip()]

    if not paths:
        st.info(f"Tidak ada {judul.lower()}.")
        return

    cols = st.columns(min(len(paths), 2))

    for i, path in enumerate(paths):
        encoded_path = quote(path.lstrip("/"), safe="")

        image_url = (
            f"{FASTAPI_URL.rstrip('/')}/logs/storage/{encoded_path}"
        )

        with cols[i % len(cols)]:
            st.caption(f"{judul} {i + 1}")

            try:
                response = requests.get(
                    image_url,
                    headers={
                        "Authorization": f"Bearer {token}"
                    },
                    timeout=20
                )

                response.raise_for_status()

                st.image(
                    response.content,
                    use_container_width=True
                )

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
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.caption("Aksi setiap log")

        for log in logs:
            col1, col2, col3, col4 = st.columns([5, 1, 1, 1])

            with col1:
                st.write(
                    f"**{log['nama_pekerja']}** - {log['tanggal_akses']}"
                )

            with col2:
                if st.button("Detail", key=f"detail_{log['id']}"):
                    st.session_state.selected_log = log
                    st.session_state.aksi_log = "detail"
                    st.rerun()

            with col3:
                if st.button("Edit", key=f"edit_{log['id']}"):
                    st.session_state.selected_log = log
                    st.session_state.aksi_log = "edit"
                    st.rerun()

            with col4:
                if st.button("Hapus", key=f"hapus_{log['id']}"):
                    st.session_state.selected_log = log
                    st.session_state.aksi_log = "delete"
                    st.rerun()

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


# AREA DETAIL, EDIT, DELETE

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

        with st.form("update_log"):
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
