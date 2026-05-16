from fastapi_mail import FastMail, MessageSchema
from app.utils.mail_config import conf


async def send_booking_email(
    email: str,
    booking_ref: str,
    customer_name: str,
    room_name: str,
    check_in: str,
    check_out: str,
    total_price: float,
):

    html = f"""
    <div style="
        font-family: Arial, sans-serif;
        background:#0f1720;
        padding:40px;
        color:white;
    ">

        <div style="
            max-width:650px;
            margin:auto;
            background:#1e293b;
            border-radius:16px;
            overflow:hidden;
            border:1px solid #334155;
        ">

            <div style="
                background:#be964c;
                padding:28px;
                text-align:center;
                color:black;
            ">
                <h1 style="margin:0;font-size:28px;">
                    HOTEL BOOKING CONFIRMATION
                </h1>

                <p style="margin-top:8px;font-size:14px;">
                    ยืนยันการจองห้องพักสำเร็จ
                </p>
            </div>

            <div style="padding:32px;">

                <p style="font-size:16px;margin-bottom:8px;">
                    สวัสดีคุณ <b>{customer_name}</b>
                </p>

                <p style="
                    color:#cbd5e1;
                    line-height:1.8;
                    font-size:14px;
                ">
                    ระบบได้รับการชำระเงินเรียบร้อยแล้ว<br>
                    Your payment has been completed successfully.
                </p>

                <div style="
                    background:#0f1720;
                    border:1px solid #334155;
                    border-radius:12px;
                    padding:24px;
                    margin-top:28px;
                    text-align:center;
                ">

                    <p style="
                        margin:0;
                        color:#94a3b8;
                        font-size:13px;
                        letter-spacing:1px;
                    ">
                        รหัสการจอง / BOOKING REFERENCE
                    </p>

                    <h1 style="
                        margin-top:12px;
                        color:#be964c;
                        letter-spacing:4px;
                        font-size:32px;
                    ">
                        {booking_ref}
                    </h1>

                </div>

                <table style="
                    width:100%;
                    margin-top:28px;
                    border-collapse:collapse;
                    font-size:14px;
                ">

                    <tr>
                        <td style="
                            padding:14px 0;
                            color:#94a3b8;
                            border-bottom:1px solid #334155;
                        ">
                            ห้องพัก / Room
                        </td>

                        <td style="
                            text-align:right;
                            border-bottom:1px solid #334155;
                        ">
                            {room_name}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            padding:14px 0;
                            color:#94a3b8;
                            border-bottom:1px solid #334155;
                        ">
                            เช็คอิน / Check-in
                        </td>

                        <td style="
                            text-align:right;
                            border-bottom:1px solid #334155;
                        ">
                            {check_in}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            padding:14px 0;
                            color:#94a3b8;
                            border-bottom:1px solid #334155;
                        ">
                            เช็คเอาท์ / Check-out
                        </td>

                        <td style="
                            text-align:right;
                            border-bottom:1px solid #334155;
                        ">
                            {check_out}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            padding:16px 0;
                            color:#94a3b8;
                            font-weight:bold;
                        ">
                            ยอดชำระ / Total
                        </td>

                        <td style="
                            text-align:right;
                            color:#be964c;
                            font-weight:bold;
                            font-size:18px;
                        ">
                            ฿{total_price:,.0f}
                        </td>
                    </tr>

                </table>

                <div style="
                    margin-top:30px;
                    padding:18px;
                    background:#161b24;
                    border-radius:10px;
                    border:1px solid #2a3347;
                ">
                    <p style="
                        margin:0;
                        color:#cbd5e1;
                        font-size:13px;
                        line-height:1.8;
                    ">
                        กรุณาแสดงรหัสการจองนี้ในวันเช็คอิน<br>
                        Please present this booking reference during check-in.
                    </p>
                </div>

                <p style="
                    margin-top:32px;
                    text-align:center;
                    color:#64748b;
                    font-size:12px;
                    line-height:1.7;
                ">
                    Thank you for choosing our hotel.<br>
                    ขอบคุณที่เลือกใช้บริการของเรา
                </p>

            </div>

        </div>

    </div>
    """

    message = MessageSchema(
        subject="Booking Confirmation | ยืนยันการจองห้องพัก",
        recipients=[email],
        body=html,
        subtype="html",
    )

    fm = FastMail(conf)

    await fm.send_message(message)
