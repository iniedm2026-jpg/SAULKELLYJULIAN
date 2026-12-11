# Updating Form Wash and Form Cure firmware

URL: https://formlabs.com/global/support/Updating-Form-Wash-and-Form-Cure-Firmware/
Descripción SEO: Formlabs occasionally releases updated firmware to fix bugs and improve functionality. Check your Form Wash and Form Cure firmware to ensure you're always up to date.
Tipo: support
Consultado: 2026-12-03


Formlabs occasionally releases new firmware versions for the Form Wash and the Form Cure to introduce features and critical updates. The FormWashCureUpdater updates firmware for both the Form Wash and the Form Cure.
To update firmware on a Form Wash or a Form Cure, connect the unit with a USB cable to a computer running the [latest version of PreForm](https://support.formlabs.com//s/article/PreForm-Release-Notes#latest). Locate and run the FormWashCureUpdater in the PreForm installation folder to check for firmware updates and to update the firmware. Update one unit at a time.

> [Warning] **Note:**
> 
> The FormWashCureUpdater is included in installations of [PreForm version 2.15.1 and later](https://support.formlabs.com//s/article/PreForm-Release-Notes).

### Windows instructions

- Install the [latest version of PreForm](https://support.formlabs.com//s/article/PreForm-Release-Notes#latest).

- Install the [Form Wash and Form Cure USB drivers](https://downloads.formlabs.com/PreForm/drivers/FormWashCureDrivers.msi). Downloading and installing the Form Wash and Form Cure USB drivers may take approximately 15 minutes to complete.

- Locate and open the installed PreForm directory. The default path is:
	

- C:\Program Files\Formlabs\PreForm (PreForm 3.20.0 and later)

- C:\Program Files (x86)\Formlabs\PreForm (PreForm 3.19.1 and earlier)

- The FormWashCureUpdater is located in a subfolder corresponding to the current PreForm version. Double-click the FormWashCureUpdater.exe file. The FormWashCureUpdater appears in a new window.
	

- If Windows prompts you to allow the program to make changes, allow the changes to run the FormWashCureUpdater.

- Connect the Form Wash or the Form Cure to a power source.

- Connect the Form Wash or the Form Cure to the computer with a USB cable. Do not disconnect the USB or power cables during the firmware update.

- When the FormWashCureUpdater detects your Form Wash or Form Cure, select **Update Firmware**.

- The FormWashCureUpdater uploads the new firmware and restarts your Form Wash or Form Cure to complete the update. The update should take approximately 20 seconds. The turntable may rotate during firmware updates on the Form Cure.

- **Firmware Up To Date** appears next to the connected unit in the main updater window. Select **Done** once the update is complete.

- Repeat **Steps 4–8 **to update firmware on additional Form Wash or Form Cure units.

- Select **Quit** to close the FormWashCureUpdater.

### macOS instructions

- Download and run the [latest PreForm installer](https://support.formlabs.com//s/article/PreForm-Release-Notes#latest). The installer includes the PreForm application and the FormWashCureUpdater.
- Drag the FormWashCureUpdater application file into the **Applications** folder.
- Open the **Applications** folder and run the FormWashCureUpdater.
- Connect the Form Wash or the Form Cure to a power source.
- Connect the Form Wash or the Form Cure to the computer using a USB cable. Do not disconnect the USB or power cables during the firmware update.
- When the FormWashCureUpdater detects your Form Wash or Form Cure, select **Update Firmware**.
- The FormWashCureUpdater uploads the new firmware and restarts your Form Wash or Form Cure to complete the update. The update should take approximately 20 seconds. The turntable may rotate during firmware updates on the Form Cure.
- **Firmware Up To Date** appears next to the connected unit in the main updater window. Select **Done** once the update is complete.
- Repeat **Steps 4–8** to update firmware on additional Form Wash or Form Cure units.
- Select **Quit** to close the FormWashCureUpdater.

### Troubleshooting

Only attempt to troubleshoot or force a firmware update if the initial attempt fails.
**Display freezes during firmware update**
Unplug the Form Wash or Form Cure then reconnect to a power source if the screen freezes during a firmware update.
If the display freezes during or after the firmware update, power cycle your Form Wash or Form Cure.

- Unplug the unit.
- Wait at least ten seconds to ensure a complete power cycle.
- Reconnect the power cable to restart the unit.
- If updating the firmware on your Form Wash or Form Cure fails, try forcing an update or contacting [Formlabs Support](https://support.formlabs.com/s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/).
**Firmware update fails**
The display on a Form Wash or Form Cure typically goes blank and won’t turn back on if a firmware update fails.

> [Warning] **Notice:**
> 
> Do not daisy chain USB cords when updating the firmware on a Form Wash or Form Cure. This may result in the machine becoming inoperable.

Forcing an update should only be considered after a Form Wash or Form Cure fails to update. To force an update:

- Install [the latest version of PreForm](https://support.formlabs.com//s/article/PreForm-Release-Notes#latest).
- Disconnect the Form Wash or Form Cure from its power source.
- Press and hold down the knob on the front panel of the unit.
- While holding down the knob, connect the Form Wash or Form Cure to a power source.
- Open and run the FormWashCureUpdater application file on your [Windows](#windows) or [Mac](#mac) computer.
- Connect the Form Wash or the Form Cure to the computer using a USB cable.

- On Windows, the **Device Manager** application should show the connected USB device as **Wash (DFU)** or **Cure (DFU)**.
- On macOS, the **System Information** application should show the connected USB device as **Wash (DFU)** or **Cure (DFU)**.

- When the FormWashCureUpdater detects the Form Wash or Form Cure, select **Update Firmware**.
- The FormWashCureUpdater uploads the new firmware and restarts the Form Wash or Form Cure to complete the update. The update should take approximately 20 seconds. Forcing a firmware update on a Form Wash or Form Cure after daisy chaining USB cords may bring the unit back online.
**FormWashCureUpdater utility crashes**
On Windows systems, if driver installation fails, FormWashCureUpdater.exe can crash when it detects your device. To resolve this, reinstall the newest drivers:

[IMG] https://formlabs-media.formlabs.com/filer_public/0b/73/0b737b3e-dbf1-4e32-93f6-45b88708f825/fwcu-update-driver-1.png (alt: Updating Form Wash or Form Cure drivers on Windows)

[IMG] https://formlabs-media.formlabs.com/filer_public/0b/73/0b737b3e-dbf1-4e32-93f6-45b88708f825/fwcu-update-driver-1.png (alt: Updating Form Wash or Form Cure drivers on Windows)

[IMG] https://formlabs-media.formlabs.com/filer_public/ee/20/ee20eb65-3e50-454b-a25d-c318e9220342/fwcu-update-driver-2.png (alt: Updating Form Wash or Form Cure drivers on Windows)

[IMG] https://formlabs-media.formlabs.com/filer_public/ee/20/ee20eb65-3e50-454b-a25d-c318e9220342/fwcu-update-driver-2.png (alt: Updating Form Wash or Form Cure drivers on Windows)

[IMG] https://formlabs-media.formlabs.com/filer_public/41/50/41506d26-665c-4c39-acc4-026b49a887b9/fwcu-update-driver-3.png (alt: Updating Form Wash or Form Cure drivers on Windows)

[IMG] https://formlabs-media.formlabs.com/filer_public/41/50/41506d26-665c-4c39-acc4-026b49a887b9/fwcu-update-driver-3.png (alt: Updating Form Wash or Form Cure drivers on Windows)

- Open Windows Device Manager.

- Expand **Other Devices** and double-click your Formlabs device. For example, **Form Cure V2 DFU** is shown here.

- Click **Update Driver…**. The **Update Drivers **window appears for the device.

- Click **Browse my computer for drivers**.

- Click **Let me pick from a list of available drivers on my computer**.

- Select **libusbK**, then click **Next**.

- Select your device. Again, the example shown here is **Cure V2 DFU**. Click **Next** and complete the installation process.

- Reopen FormWashCureUpdater.exe and retry the firmware update.

**FormWashCureUpdater utility does not recognize connected machine**

If the FormWashCureUpdater utility does not recognize a connected machine:

- Check that the machine is powered on.

- Try a different USB port on your computer, if one is available.

- Try a different USB cable, if one is available.

Form Cure V2 and Form Cure L V2 units do not support connectivity via USB C-to-C cables. When updating firmware, use a USB A-to-C that supports data transfer (with a dongle if needed to connect to your computer).

**Contact Support**

Contact [Formlabs Support](https://support.formlabs.com//s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/) for additional help with the FormWashCureUpdater.

Please provide the following information:

- Operating system and version

- [PreForm version](https://support.formlabs.com//s/article/How-do-I-update-PreForm)

- [Form Wash](https://support.formlabs.com//s/article/Receiving-and-Setting-Up-Form-Wash#serial) or [Form Cure](https://support.formlabs.com//s/article/Form-Cure-Overview-and-Set-Up#serial) serial name

- FormWashCureUpdater log file

To download the FormWashCureUpdater log file on Windows:

- Press the Windows key + E on your keyboard to open the **File Explorer**.

- Follow the [Windows instructions](https://support.microsoft.com/en-us/help/14201/windows-show-hidden-files) to show hidden files in **File Explorer**.

- In **File Explorer**, navigate to C:\Users\[USERNAME]\AppData\Local\Formlabs\FormlabsFirmwareUpdaterLogs, replacing USERNAME with your local user name.
	

- If you're not sure what your username is, navigate to C:Users to view a list of usernames in use on the computer.

- Send the FormWashCureUpdater log file log.txt to [Formlabs Support](https://support.formlabs.com//s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/).

To download the FormWashCureUpdater log file on macOS:

- Hold the Option key on your keyboard, and click the **Go** menu at the top of the screen.

- Select **Library** from the **Go** menu (while holding down the Option key) to access the hidden folder.

- In **Library**, select the **Applications Support** folder.

- In **Application Support**, navigate to /Formlabs/FormlabsFirmwareUpdater/Logs/.

- Send the FormWashCureUpdater log file log.txt to [Formlabs Support](https://support.formlabs.com//s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/).

### Additional resources

- Show hidden files on Windows 7/10/8.1 [[EN](https://support.microsoft.com/en-us/help/14201/windows-show-hidden-files)] [[DE](https://support.microsoft.com/de-de/help/14201/windows-show-hidden-files)] [[ES](https://support.microsoft.com/es-es/help/14201/windows-show-hidden-files)] [[FR](https://support.microsoft.com/fr-fr/help/14201/windows-show-hidden-files)] [[IT](https://support.microsoft.com/it-it/help/14201/windows-show-hidden-files)] [[JA](https://support.microsoft.com/ja-jp/help/14201/windows-show-hidden-files)] [[ZH](https://support.microsoft.com/zh-cn/help/14201/windows-show-hidden-files)]
