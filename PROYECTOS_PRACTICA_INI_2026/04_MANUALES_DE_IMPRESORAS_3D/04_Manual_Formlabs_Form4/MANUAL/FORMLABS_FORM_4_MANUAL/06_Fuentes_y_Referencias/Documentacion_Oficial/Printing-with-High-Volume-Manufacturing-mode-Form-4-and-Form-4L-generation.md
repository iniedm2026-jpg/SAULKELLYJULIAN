# Printing with High Volume Manufacturing mode (Form 4 and Form 4L generation)

URL: https://formlabs.com/global/support/Printing-with-High-Volume-Manufacturing-mode-Form-4-and-Form-4L-generation/
Descripción SEO: For more industrial applications with higher throughput requirements, slowdowns from resin preheating and mid-print resin tank fills can add up. Use High Volume Manufacturing mode to keep your printer ready at all times.
Tipo: support
Consultado: 2026-12-03


Before a Formlabs SLA printer starts a print, it fills the resin tank, heats and mixes the resin, and checks for debris. For most users, this process does not have a significant impact on workflow. For more industrial applications with higher throughput requirements, slowdowns from resin preheating and mid-print resin tank fills can add up.

On Form 4 and Form 4L generation printers running firmware 1.15.0 or later, you can enable **High Volume Manufacturing** mode to keep your printer ready at all times. To enable **High Volume Manufacturing** mode:

	
- On the printer’s touchscreen, tap **Settings > Configuration**. The **Configuration** screen appears.
	
- Toggle **High Volume Manufacturing mode** to **ON**. The toggle turns blue and a small factory icon appears in the status bar at the top of the screen.

[IMG] https://formlabs-media.formlabs.com/filer_public/55/1d/551d4864-4b49-41d1-ad99-4c8ba9f8f882/f4l-hvm-enabled-icon.png (alt: Form 4L generation printer with High Volume Manufacturing mode enabled)

[IMG] https://formlabs-media.formlabs.com/filer_public/55/1d/551d4864-4b49-41d1-ad99-4c8ba9f8f882/f4l-hvm-enabled-icon.png (alt: Form 4L generation printer with High Volume Manufacturing mode enabled)

When you enable **High Volume Manufacturing** mode, the printer:

- Keeps the resin tank filled at all times, not just immediately before a print starts
- Holds the resin at its target temperature for up to 75 minutes
- Mixes the resin in the resin tank continuously, with the same frequency and speed as it normally would during the preprint process for the inserted resin
- After 75 minutes, the printer runs the mixer once every 10 seconds for 4 days, keeping your resin mixed during longer breaks in production such as weekends and holidays.

- Disables the separate **Resin preheating** toggle
