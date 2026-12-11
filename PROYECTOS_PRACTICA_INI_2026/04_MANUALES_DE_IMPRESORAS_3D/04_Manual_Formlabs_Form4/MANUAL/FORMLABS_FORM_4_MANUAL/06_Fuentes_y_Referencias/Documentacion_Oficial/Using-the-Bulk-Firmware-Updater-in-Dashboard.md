# Using the Bulk Firmware Updater in Dashboard

URL: https://formlabs.com/global/support/Using-the-Bulk-Firmware-Updater-in-Dashboard/
Descripción SEO: The Bulk Firmware Updater in Dashboard lets you manage and update firmware versions across multiple printers.
Tipo: support
Consultado: 2026-12-03


The Bulk Firmware Updater in Fleet Control lets you manage and update [firmware versions](/global/support/Firmware-Release-Notes/) across multiple printers on Dashboard.
If the printer is idle and not running a print job, the updates start automatically. If the printer is running a print job, the update starts once the print job is complete.

[IMG] https://formlabs-media.formlabs.com/filer_public/49/45/4945bd99-c209-440e-8ad8-33ce0991fce5/update-icons.png (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/49/45/4945bd99-c209-440e-8ad8-33ce0991fce5/update-icons.png (alt: alttext)

> [Warning] **Note:**
> 
> The Bulk Firmware Updater is available in [Dashboard](https://formlabs.com/global/dashboard/). 
> 
> Only administrators of a printer group have access to the Bulk Firmware Updater. The Bulk Firmware Updater is not visible to printer group members. [Change the roles of members in a printer group](/global/support/Managing-a-Printer-Group-with-Dashboard/#admin-group) to allow others to manage printer firmware.

### Manage update preferences for an individual printer with Dashboard

**Enabling automatic updates on a printer**

- Open Dashboard.
- Click **Printers**. The **Printers** screen appears.
- Click the **Manage updates** button in the printer group heading. The firmware management panel appears and outlines all your printers and their respective firmware versions.
- Select the firmware of the printer you wish to update. A dropdown menu appears, letting you choose between **Automatic updates** and **Manual update**.
- Select **Automatic updates**. The printer’s entry in the **Changes** column updates to reflect your selection.
- Click **Apply** to save changes.

[IMG] https://formlabs-media.formlabs.com/filer_public/82/eb/82eb456a-af6f-4002-97bc-aea3e1c1b0c8/singleprinter_automaticupdate.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/82/eb/82eb456a-af6f-4002-97bc-aea3e1c1b0c8/singleprinter_automaticupdate.mp4

**Manually updating a single printer’s firmware**

- Open Dashboard.
- Click **Printers**. The **Printers** screen appears.
- Click the **Manage updates** button in the printer group heading. The firmware management panel appears and outlines all your printers and their respective firmware versions.
- Select the firmware of the printer you wish to update. A dropdown menu appears, letting you choose between **Automatic updates** and **Manual update**.
- Hover your cursor over** Manual update**. A list appears that displays the printer’s five most recent firmware versions.
- Select the firmware version you wish to upload to the printer. The printer’s entry in the **Changes** column updates to reflect your selection.
- Click **Apply** to save changes.

[IMG] https://formlabs-media.formlabs.com/filer_public/8e/b0/8eb0fd1f-476a-4150-a6e8-ae7310e5dee7/manual-update-single-printer.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/8e/b0/8eb0fd1f-476a-4150-a6e8-ae7310e5dee7/manual-update-single-printer.mp4

### Manage update preferences for multiple printers with the Bulk Firmware Updater

Enable automatic updates for your entire fleet or push a manual update to update all of your printers to their latest firmware version.
**Enabling automatic updates on multiple printers**

- Open Dashboard.
- Click **Printers**. The **Printers** screen appears.
- Click the **Manage updates** button in the printer group heading. The firmware management panel appears and outlines all your printers and their respective firmware versions.
- In the printer header click **Set all to**. A dropdown menu appears, letting you choose between **Automatic updates** and **Manual update**.
- Select **Automatic updates**. The **Changes** column updates to reflect your selection.
- Click **Apply** to save changes.

[IMG] https://formlabs-media.formlabs.com/filer_public/29/3b/293bb791-f2e0-4785-8c9a-51e23325d080/bulk-automaticupdate.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/29/3b/293bb791-f2e0-4785-8c9a-51e23325d080/bulk-automaticupdate.mp4

**Manually updating multiple printers to their latest firmware**

- Open Dashboard.
- Click **Printers**. The **Printers** screen appears.
- Click the **Manage updates** button in the printer group heading. The firmware management panel appears and outlines all your printers and their respective firmware versions.
- In the printer header click **Set all to**. A dropdown menu appears, letting you choose between **Automatic updates** and **Manual update**.
- Hover your cursor over **Manual update** and select **To latest firmware**. The **Changes** column updates to reflect your selection.
- Click **Apply** to save changes.

[IMG] https://formlabs-media.formlabs.com/filer_public/5c/d0/5cd005aa-8598-4439-8c98-6e4b7b57b545/bulk-manualupdate.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/5c/d0/5cd005aa-8598-4439-8c98-6e4b7b57b545/bulk-manualupdate.mp4

Different printer models (e.g., Form 3, Form 3L, or Fuse 1) have different firmware versions, so you cannot manually select a single firmware version for a mixed set of printers. To update a set of printers to a specific firmware version, filter the printer group by printer type.

[IMG] https://formlabs-media.formlabs.com/filer_public/a8/21/a8219971-24c4-4601-a1a4-3523157b826c/manualupdate-withfilterf3.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/a8/21/a8219971-24c4-4601-a1a4-3523157b826c/manualupdate-withfilterf3.mp4

When adjusting firmware update settings, you can use all available filters with the exception of the **Printer Group** filter. For example, you can filter the printer group to all Form 3 printers to narrow your list of printers. Click **Apply** to save your changes. After clicking **Apply**, updates start immediately if applicable. Click **Cancel** to revert all changes.

> [Warning] **Note:**
> 
> Filtering does not revert previous unapplied changes. If you change the firmware versions for your Fuse printers, then filter for Form 3 printers, both Fuse and Form 3 printer firmware changes take effect when you click **Apply**.

