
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

# DETAIL LOG
with st.expander("Detail Log"):
    try:
        all_logs = request(
            "GET",
            "/logs/",
            token=token,
            params={"offset": 0, "limit": 1000}
        )

        if all_logs:
            selected = st.selectbox(
                "Pilih log",
                all_logs,
                format_func=lambda log: (
                    f"{log['nama_pekerja']} - {log['tanggal_akses']}"
                )
            )

            st.json(selected)

            # FOTO RAW
            tampilkan_foto(
                "Foto Raw",
                selected.get("path_gambar_raw")
            )

            # FOTO HASIL DETEKSI
            tampilkan_foto(
                "Foto Hasil Deteksi",
                selected.get("path_gambar_terdeteksi")
            )

        else:
            st.info("Belum ada data log.")

    except Exception as e:
        st.error(f"Gagal menampilkan detail log: {e}")


# EDIT LOG
with st.expander("Edit Log"):
    try:
        all_logs = request(
            "GET",
            "/logs/",
            token=token,
            params={"offset": 0, "limit": 1000}
        )

        if all_logs:
            selected_edit = st.selectbox(
                "Pilih log untuk diedit",
                all_logs,
                format_func=lambda log: (
                    f"{log['nama_pekerja']} - {log['tanggal_akses']}"
                ),
                key="edit_log"
            )

            with st.form("update_log"):
                uid = st.text_input(
                    "RFID UID", value=selected_edit["uid_rfid"]
                )
                nama = st.text_input(
                    "Nama Pekerja", value=selected_edit["nama_pekerja"]
                )
                keputusan = st.checkbox(
                    "Akses diterima",
                    value=selected_edit["keputusan_akses"]
                )

                if st.form_submit_button("Update"):
                    request(
                        "PATCH",
                        f"/logs/{selected_edit['id']}",
                        token=token,
                        json={
                            "uid_rfid": uid,
                            "nama_pekerja": nama,
                            "keputusan_akses": keputusan
                        }
                    )
                    st.success("Log berhasil diperbarui")
                    st.rerun()

    except Exception as e:
        st.error(f"Gagal edit log: {e}")
# DELETE LOG
with st.expander("Hapus Log"):
    try:
        all_logs = request(
            "GET",
            "/logs/",
            token=token,
            params={"offset": 0, "limit": 1000}
        )

        if all_logs:
            selected_delete = st.selectbox(
                "Pilih log untuk dihapus",
                all_logs,
                format_func=lambda log: (
                    f"{log['nama_pekerja']} - {log['tanggal_akses']}"
                ),
                key="delete_log"
            )

            confirm = st.checkbox("Saya yakin ingin menghapus log")

            if st.button("Hapus Log", type="primary"):
                if confirm:
                    request(
                        "DELETE",
                        f"/logs/{selected_delete['id']}",
                        token=token,
                        params={"id_log": selected_delete["id"]}
                    )

                    st.success("Log berhasil dihapus")
                    st.rerun()
                else:
                    st.warning("Konfirmasi penghapusan terlebih dahulu")

    except Exception as e:
        st.error(f"Gagal hapus log: {e}")

