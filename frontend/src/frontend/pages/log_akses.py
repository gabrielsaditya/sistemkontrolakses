
import streamlit as st
import pandas as pd
import requests
import io

from urllib.parse import quote
from st_aggrid import AgGrid, GridOptionsBuilder, JsCode
from frontend.api.client import request
from config import FASTAPI_URL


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

        # KOLOM AKSI
        df["_aksi"] = ""

        action_renderer = JsCode("""
            class ActionRenderer {
                init(params) {
                    this.params = params;
                    this.eGui = document.createElement('div');

                    this.eGui.innerHTML = `
                        <div style="
                            display:flex;
                            gap:6px;
                            align-items:center;
                            height:100%;
                        ">
                            <button data-action="detail"
                                style="cursor:pointer">Detail</button>

                            <button data-action="edit"
                                style="cursor:pointer">Edit</button>

                            <button data-action="delete"
                                style="cursor:pointer">Hapus</button>
                        </div>
                    `;

                    this.clickHandler = (event) => {
                        const button = event.target.closest('button');

                        if (!button) return;

                        event.stopPropagation();

                        params.node.setDataValue(
                            '_aksi',
                            button.dataset.action
                        );
                    };

                    this.eGui.addEventListener(
                        'click',
                        this.clickHandler
                    );
                }

                getGui() {
                    return this.eGui;
                }

                refresh() {
                    return true;
                }

                destroy() {
                    this.eGui.removeEventListener(
                        'click',
                        this.clickHandler
                    );
                }
            }
        """)

        gb = GridOptionsBuilder.from_dataframe(df)

        gb.configure_default_column(
            sortable=True,
            filter=True,
            resizable=True,
            editable=False
        )

        gb.configure_column(
            "_aksi",
            headerName="Aksi",
            cellRenderer=action_renderer,
            editable=False,
            sortable=False,
            filter=False,
            width=230,
            pinned="right"
        )

        grid_options = gb.build()

        grid_response = AgGrid(
            df,
            gridOptions=grid_options,
            height=400,
            theme="streamlit",
            allow_unsafe_jscode=True,
            update_on=["cellValueChanged"],
            fit_columns_on_grid_load=True,
            key="log_access_grid"
        )

        # EXPORT
        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                "Export CSV",
                data=df.drop(columns=["_aksi"]).to_csv(index=False),
                file_name="log_akses.csv",
                mime="text/csv"
            )

        with col2:
            output = io.BytesIO()

            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                df.drop(columns=["_aksi"]).to_excel(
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

        # DETEKSI AKSI DARI BARIS
        grid_data = grid_response.data

        if isinstance(grid_data, pd.DataFrame):
            clicked = grid_data[grid_data["_aksi"].isin(
                ["detail", "edit", "delete"]
            )]

            if not clicked.empty:
                row = clicked.iloc[-1].to_dict()

                st.session_state.selected_log = next(
                    (log for log in logs if log["id"] == row["id"]),
                    None
                )

                st.session_state.aksi_log = row["_aksi"]

                st.rerun()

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


# AREA DETAIL / EDIT / DELETE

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
                value=selected["uid_rfid"],
                key=f"uid_{selected['id']}"
            )

            nama = st.text_input(
                "Nama Pekerja",
                value=selected["nama_pekerja"],
                key=f"nama_{selected['id']}"
            )

            keputusan = st.checkbox(
                "Akses diterima",
                value=selected["keputusan_akses"],
                key=f"keputusan_{selected['id']}"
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
