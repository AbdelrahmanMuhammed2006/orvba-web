const nodemailer = require('nodemailer');

async function sendOtpEmail(recipientEmail, recipientName, otp) {
  const user = process.env.SMTP_USER;
  const pass = process.env.SMTP_PASS;
  const safeRecipientName = String(recipientName || '').replace(/[&<>"']/g, (character) => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
  })[character]);

  if (!user || !pass) {
    return { sent: false, reason: 'smtp_not_configured' };
  }

  try {
    const transporter = nodemailer.createTransport({
      host: process.env.SMTP_HOST || 'smtp.gmail.com',
      port: Number(process.env.SMTP_PORT) || 587,
      secure: false,
      auth: { user, pass }
    });

    await transporter.sendMail({
      from: process.env.SMTP_FROM || 'no-reply@orvba.com',
      to: recipientEmail,
      subject: 'ORVBA Password Reset OTP',
      html: `
        <div style="font-family: Arial, sans-serif; padding: 20px; background: #f4f7f6;">
          <div style="max-width: 500px; margin: 0 auto; background: #ffffff; padding: 30px; border-radius: 10px;">
            <h2 style="color: #1e3c72; text-align: center;">Password Reset OTP</h2>
            <p>Hello <strong>${safeRecipientName}</strong>,</p>
            <p>Your 6-digit password reset OTP code is:</p>
            <div style="text-align: center; margin: 24px 0; font-size: 28px; font-weight: bold; letter-spacing: 6px; color: #f39c12;">
              ${otp}
            </div>
            <p style="color: #777777; font-size: 12px;">This code expires in 15 minutes.</p>
          </div>
        </div>
      `
    });

    return { sent: true };
  } catch (err) {
    return { sent: false, reason: err.message };
  }
}

module.exports = { sendOtpEmail };
