from openpyxl import Workbook
from io import BytesIO


# ==========================================================
# SINGLE CHANNEL EXPORT
# ==========================================================

def export_channel_excel(
    songs,
    channel_name=None,
):

    wb = Workbook()

    ws = wb.active
    ws.title = "Songs"


    ws.append(
        [
            "No",
            "Judul",
            "Artis",
            "Tanggal Rilis",
            "Status Rilis",
        ]
    )


    for no, song in enumerate(
        songs,
        start=1,
    ):

        ws.append(
            [
                no,
                song["title"],
                song["artist"],
                song["release_date"],
                song["status"],
            ]
        )


    auto_width(ws)


    output = BytesIO()

    wb.save(output)

    output.seek(0)

    return output





# ==========================================================
# ALL CHANNEL EXPORT
# ==========================================================

def export_all_channels_excel(
    songs,
):

    wb = Workbook()


    # hapus sheet default
    wb.remove(
        wb.active
    )


    # ======================================================
    # GROUP BY CHANNEL
    # ======================================================

    channels = {}


    for song in songs:

        channel = song["channel_name"]


        if channel not in channels:

            channels[channel] = []


        channels[channel].append(song)



    # ======================================================
    # SUMMARY SHEET
    # ======================================================

    ws_summary = wb.create_sheet(
        title="SUMMARY"
    )


    ws_summary.append(
        [
            "Channel",
            "Total Songs",
        ]
    )


    for channel_name, items in channels.items():

        ws_summary.append(
            [
                channel_name,
                len(items),
            ]
        )


    auto_width(
        ws_summary
    )



    # ======================================================
    # CHANNEL SHEETS
    # ======================================================

    for channel_name, items in channels.items():


        # Excel sheet max 31 karakter

        sheet_name = channel_name[:31]


        ws = wb.create_sheet(
            title=sheet_name
        )


        ws.append(
            [
                "No",
                "Judul",
                "Artis",
                "Tanggal Rilis",
                "Status Rilis",
            ]
        )



        for no, song in enumerate(
            items,
            start=1,
        ):

            ws.append(
                [
                    no,
                    song["title"],
                    song["artist"],
                    song["release_date"],
                    song["status"],
                ]
            )



        auto_width(
            ws
        )



    # ======================================================
    # RETURN FILE
    # ======================================================

    output = BytesIO()

    wb.save(output)

    output.seek(0)


    return output





# ==========================================================
# AUTO WIDTH HELPER
# ==========================================================

def auto_width(
    ws,
):

    for column in ws.columns:


        max_length = max(
            len(
                str(cell.value)
            )
            if cell.value
            else 0

            for cell in column
        )


        ws.column_dimensions[
            column[0].column_letter
        ].width = max_length + 3
