
import streamlit as st
import pandas as pd

from frontend.api.client import request


st.title("Manajemen Sesi Pengujian")

token = st.session_state.token


# CREATE SESI
with st.expander("Buat Sesi Pengujian"):
    with st.form("create_sesi"):
        nama_sesi = st.text_input("Nama Sesi")
        deskripsi = st.text_area("Deskripsi")

        if st.form_submit_button("Buat Sesi"):
            try:
                request(
                    "POST",
                    "/pengujian/",
                    token=token,
                    json={
                        "nama_sesi": nama_sesi,
                        "deskripsi": deskripsi
                    }
                )

                st.success("Sesi berhasil dibuat")
                st.rerun()

            except Exception as e:
                st.error(f"Gagal membuat sesi: {e}")


st.divider()


# GET ALL SESI
try:
    sesi = request(
        "GET",
        "/pengujian/",
        token=token
    )

    st.subheader(f"Data Sesi Pengujian ({len(sesi)})")

    if sesi:
        df = pd.DataFrame(sesi)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Export CSV",
            data=df.to_csv(index=False),
            file_name="data_pengujian.csv",
            mime="text/csv"
        )

        st.divider()

        # PILIH SESI
        daftar_sesi = {
            f"{item['nama_sesi']} ({item['id']})": item
            for item in sesi
        }

        pilihan = st.selectbox(
            "Pilih Sesi Pengujian",
            options=list(daftar_sesi.keys())
        )

        selected = daftar_sesi[pilihan]
        id_sesi = selected["id"]

        st.subheader("Aksi Sesi")

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("Detail", use_container_width=True):
                st.session_state.detail_sesi = selected
                st.rerun()

        with col2:
            if st.button(
                "Akhiri Sesi",
                use_container_width=True,
                disabled=selected["status"] != "aktif"
            ):
                try:
                    request(
                        "PATCH",
                        f"/pengujian/{id_sesi}/stop",
                        token=token
                    )

                    st.success("Sesi berhasil diakhiri")
                    st.rerun()

                except Exception as e:
                    st.error(f"Gagal mengakhiri sesi: {e}")

        with col3:
            if st.button(
                "Hapus Sesi",
                use_container_width=True
            ):
                st.session_state.hapus_sesi = selected
                st.rerun()

    else:
        st.info("Belum ada sesi pengujian.")

except Exception as e:
    st.error(f"Gagal mengambil data sesi: {e}")


# DETAIL SESI
if st.session_state.get("detail_sesi"):
    st.divider()
    st.subheader("Detail Sesi")
    st.json(st.session_state.detail_sesi)

    if st.button("Tutup Detail"):
        st.session_state.detail_sesi = None
        st.rerun()


# DELETE SESI
if st.session_state.get("hapus_sesi"):
    selected = st.session_state.hapus_sesi

    st.divider()
    st.subheader("Konfirmasi Hapus Sesi")

    st.warning(
        f"Yakin ingin menghapus sesi {selected['nama_sesi']}?"
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Ya, Hapus", type="primary"):
            try:
                request(
                    "DELETE",
                    f"/pengujian/{selected['id']}",
                    token=token
                )

                st.session_state.hapus_sesi = None
                st.success("Sesi berhasil dihapus")
                st.rerun()

            except Exception as e:
                st.error(f"Gagal menghapus sesi: {e}")

    with col2:
        if st.button("Batal"):
            st.session_state.hapus_sesi = None
            st.rerun()


# DELETE ALL SESI
st.divider()
st.subheader("Penghapusan Data")

if st.button("Hapus Semua Sesi", type="primary"):
    st.session_state.konfirmasi_hapus_semua = True

if st.session_state.get("konfirmasi_hapus_semua"):
    st.warning(
        "PERINGATAN: Semua sesi pengujian yang sudah selesai akan dihapus. "
        "Pastikan tidak ada data yang masih diperlukan."
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Konfirmasi Hapus Semua"):
            try:
                request(
                    "DELETE",
                    "/pengujian/",
                    token=token
                )

                st.session_state.konfirmasi_hapus_semua = False
                st.success("Semua sesi berhasil dihapus")
                st.rerun()

            except Exception as e:
                st.error(f"Gagal menghapus semua sesi: {e}")

    with col2:
        if st.button("Batalkan"):
            st.session_state.konfirmasi_hapus_semua = False
            st.rerun()
