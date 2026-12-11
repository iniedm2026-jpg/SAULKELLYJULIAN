# PreForm software issues and troubleshooting

URL: https://formlabs.com/global/support/PreForm-Software-Issues/
Descripción SEO: PreForm print preparation software helps configure 3D files for printing. Click Repair within PreForm if prompted when experiencing a FILE IMPORT or BROKEN MODELS DETECTED error. Before attempting troubleshooting, ensure you are running the latest versions of firmware and software.
Tipo: support
Consultado: 2026-12-03


PreForm print preparation software helps configure 3D files for printing. Always ensure you are running the latest version of [firmware](https://support.formlabs.com//s/article/Firmware-Release-Notes#latest) and [software](https://support.formlabs.com//s/article/PreForm-Release-Notes#latest) before attempting troubleshooting. If you are experiencing an error message on a printer's touchscreen, check the support article for your printer to learn more:

- [Form 4 generation error messages](/global/support/Form-4-generation-error-messages/)
- [Fuse 1 generation error messages](/global/support/Fuse-1-error-messages/)
- [Form 3L/Form 3BL error messages](https://support.formlabs.com//s/article/Form-3L-Form-3BL-error-messages)
- [Form 3/Form 3B error messages](https://support.formlabs.com//s/article/Form-3-error-messages)
- [Form 2 error messages](https://support.formlabs.com//s/article/Form-2-Error-Messages)

> [Warning] **Tip:**
> 
> Download [PreForm log files](https://support.formlabs.com//s/article/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer#preform-logs) and [printer diagnostic logs](https://support.formlabs.com//s/article/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer#printer-logs) to aid [Formlabs Support](https://support.formlabs.com//s/contact-support) in troubleshooting your problem.

### Downloading the PreForm log file

To access the PreForm log file:

- Open PreForm.
- Click **Help > Open Log Directory**. The PreForm logs folder opens.
- Attach the log.txt file when contacting [Formlabs Support](https://support.formlabs.com//s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/).
To manually access the PreForm log file:
**macOS**
To download the PreForm log file on macOS:

- Hold the Option key on your keyboard, and click the **Go** menu in the **Finder** menu bar at the top of the screen.
- Select **Library** from the **Go** menu (while holding down the Option key) to access the hidden folder.
- In **Library**, select the **Application Support** folder.
- In **Applications Support**, navigate to /Formlabs/PreForm/Logs/log.txt.
- Attach the log.txt file when contacting [Formlabs Support](https://support.formlabs.com//s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/).
**Windows**
To download the PreForm log file on Windows:

- Press the Windows key + E on your keyboard to open the **File Explorer**.
- Follow the Windows instructions to show hidden files in the **File Explorer**.
- In **File Explorer**, navigate to C:UsersUSERNAMEAppDataLocalFormlabsPreFormLogs, replacing USERNAME with your local user name.

- If you're not sure what your user name is, navigate to C:Users to view a list of user names in use on the computer.

- Attach the log.txt file when contacting [Formlabs Support](https://support.formlabs.com//s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/).
For information about printer and accessory logs, see [Downloading and sending diagnostic logs](/global/support/Downloading-and-sending-diagnostic-logs/).

### Software bugs

We are always working to improve our software and appreciate your help in spotting potential problems. If you encounter what you think is a software bug, check if you have the latest version of [PreForm software](https://formlabs.com/global/software/#preform/) installed. If the bug persists after updating PreForm, contact [Formlabs Support](https://support.formlabs.com//s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/) with details, screenshots of your experience, and information about your operating system, PreForm version, graphics card, and processor. Our support team will resolve the issue as soon as possible.

### Software crashing

The most common causes of a software crash are out-of-date graphics card drivers and large STL/OBJ/3MF files. Make sure the file you import is not too large (100 MB or greater). Contact your computer manufacturer to update your graphics card drivers if you are experiencing frequent crashes.

### Unable to open PreForm/Application error (Windows)

**PreForm gets stuck on splash screen**
When you open PreForm, it displays a splash screen with the software version number, copyright information, and a highlighted Formlabs product while it loads. Various software issues can cause PreForm to hang at this splash screen and not finish loading. To resolve this issue:

- Uninstall and reinstall PreForm.
- Uninstall the current version of PreForm and [roll back to a previous version](/global/support/PreForm-Release-Notes/).
- Try opening PreForm in [compatibility mode](https://support.microsoft.com/en-us/windows/make-older-apps-or-programs-compatible-with-the-latest-version-of-windows-783d6dd7-b439-bdb0-0490-54eea0f45938).
- Use the Windows [Program Install and Uninstall troubleshooter](https://support.microsoft.com/en-us/topic/fix-problems-that-block-programs-from-being-installed-or-removed-cca7d1b6-65a9-3d98-426b-e9f927e1eb4d) to uninstall PreForm and remove any associated registry keys, then reinstall PreForm.
- If the issue persists, contact [Formlabs Support](https://support.formlabs.com/s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/) and [attach the PreForm log file to your message](#preform-logs).
**PreForm fails to open with **Application Error****
As of [PreForm version 3.29.0 and later](/global/support/PreForm-Release-Notes/#latest), PreForm requires the installation of Visual Studio 2015, 2017, 2019, and 2022 to support Dental Workspace functionality in Windows. If the runtime library is not installed, PreForm cannot open and displays the error message **PreForm.exe - Application Error**.

[IMG] https://formlabs-media.formlabs.com/filer_public/79/68/79685cad-bdeb-4806-812f-3c9c0f8ca6af/application-error.png (alt: Preform error messaged Application Error)

[IMG] https://formlabs-media.formlabs.com/filer_public/79/68/79685cad-bdeb-4806-812f-3c9c0f8ca6af/application-error.png (alt: Preform error messaged Application Error)

To resolve this issue:

- Download and install the latest [Visual Studio 2015, 2017, 2019, and 2022](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist?view=msvc-170#visual-studio-2015-2017-2019-and-2022) version for X64 architecture.
- If the issue persists after downloading and installing Visual Studio, contact [Formlabs Support](https://support.formlabs.com/s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/).

### Update Error (macOS)

Starting with PreForm 3.56, PreForm requires macOS 13 or later. If you are on an earlier version of macOS and try to update to PreForm 3.56 or later, PreForm will display an **Update Error** message. To resolve this issue, update to macOS 13 or later, then try updating PreForm again. If you cannot update your operating system, you will not be able to update PreForm.

[IMG] https://formlabs-media.formlabs.com/filer_public/6f/2e/6f2ef5c3-7687-49a0-9a1e-1075b9bb4884/pf-update-error-3-56.png (alt: PreForm Update Error)

[IMG] https://formlabs-media.formlabs.com/filer_public/6f/2e/6f2ef5c3-7687-49a0-9a1e-1075b9bb4884/pf-update-error-3-56.png (alt: PreForm Update Error)

### PreForm is slow to open (macOS)

Starting with PreForm 3.56, PreForm requires macOS 13 or later. Some macOS users may encounter an increased load time during the first application launch following the update. This initialization process will occur on the first launch each time you update PreForm (after version 3.56.0) until Formlabs releases a native ARM64 build of PreForm for macOS.

### PreForm fails to discover printer

When you install or launch PreForm for the first time, your operating system will confirm if you want to give the program access to your local network. If you dismiss the request, deny access, or the operating system fails to show the request, PreForm will be unable to connect to any networked printers, even if your computer is on the same network as those printers.

If your corporate IT policies prevent you from granting PreForm access to your local network, contact [Formlabs Support](https://support.formlabs.com/s/contact-support).

#### macOS

To grant local network access on macOS:

	
- Click the Apple menu icon in the top-left corner and select **System Settings > Privacy & Security > Local Network**.
	
- Enable local network access for PreForm.

#### Windows

To grant local network access on Windows:

	
- Select **Settings > Privacy & Security > Windows Security > Firewall & Network Protection > Allow an App through Firewall**.
	
- Grant PreForm **Public/Private** permissions.
	
		
- Only private network permissions are required if your network’s profile is marked as private. To mark a network as private, go to **Settings > Network & Internet > Properties** (for current network) and change the network profile type.

### File import error message

PreForm warns you if an STL/OBJ/3MF file has flipped faces or other irregularities. When detected, the software offers to attempt an automatic repair. Check the support article [Preparing a valid model in PreForm](https://support.formlabs.com//s/article/Start-with-a-Good-STL-or-OBJ-File) to learn more about what features cause a **FILE IMPORT** or **BROKEN MODELS DETECTED** error. Changes to the model's mesh may be necessary.
If the repair is successful:

- [Slice through the model](https://support.formlabs.com//s/article/Inspecting-layers-with-the-Slicer-tool-in-PreForm) to ensure that there are no unknown values causing holes or other irregularities.
- [Support your model](https://support.formlabs.com//s/article/What-Supports-Do).
- [Orient your model](https://support.formlabs.com//s/article/Moving-and-rotating-a-model-in-PreForm).
- [Save your model as a FORM file](https://support.formlabs.com//s/article/Saving-changes-in-PreForm).

### Graphical issues

A variety of factors can cause unusual graphical issues and artifacts, such as:

	
- Models are not rendering in PreForm, or are rendering incorrectly
	
- PreForm does not register clicks in the 3D view
	
- Text is missing from PreForm
	
- White screens, such as the Dashboard login screen

To resolve these issues:

	
- **Run as administrator (Windows only):** Right-click on the PreForm application and select Run as Administrator. Some computers have security settings which prevent PreForm from running correctly unless run as an administrator.
	
- **Reinstall PreForm: **Uninstall PreForm and delete the QtWebEngine folder (if present) in C:\Users\USERNAME\AppData\Local\Formlabs\PreForm\ (Windows) or /Formlabs/PreForm/ (macOS). Reinstall the latest version of PreForm.
	
- **Use software rendering mode (Windows only)**
	
		
- Navigate to the PreForm installation folder. By default, this is:
		
			
- C:\Program Files (x86)\Formlabs\PreForm (PreForm 3.19.1 and earlier)
			
- C:\Program Files\Formlabs\PreForm (PreForm 3.20.0 and later)
		

		
		
- Double-click on the **PreForm (Software Rendering)** application. PreForm launches in Software Rendering mode.
		
- If software rendering mode resolves the issue, update your graphics card drivers.
	

	
	
- **Update Dell Backup & Recovery (Windows: Dell users only):** Some Dell computers come with a utility called Dell Backup & Recovery. A problem with older versions of this program can sometimes crash PreForm. Check for this program and update it if you are using version 1.9.2.8 or older.
	
- **Disable antivirus software: **Some antivirus software can block some or all of PreForm’s functions. Temporarily disable your computer’s antivirus and/or add an exception for PreForm. If this resolves the issue, you may need to adjust your antivirus settings to allow PreForm to run.
	
- **Disconnect from external monitors:** Connecting a computer that is running PreForm to multiple or external monitors can affect how PreForm displays, especially if the monitors are of an unusual resolution. Try disconnecting any external monitors and restarting PreForm.
	
- **Disconnect your 3D mouse:** Connecting a computer that is running PreForm to a 3D mouse can affect how PreForm displays. Try disconnecting the 3D mouse, if present, and restart PreForm.

### 3Dconnexion 3D mouse not working

3Dconnexion 3D mice may not work correctly with older versions of PreForm due to driver incompatibilities. If you are having issues with your 3Dconnexion 3D mouse, [update PreForm to version 3.11 or later](/global/support/PreForm-Release-Notes/).

### Offset cursor with multiple monitors

When using PreForm on multiple monitors with different resolutions, the cursor may be offset from the true location on screen. To resolve, close out all instances of PreForm and restart the application. In rare instances where the issue persists, [reinstall the latest version of PreForm](/global/support/PreForm-Release-Notes/).

### Firmware compatibility

If you update your printer’s firmware after adding a print job to its queue, the printer may be unable to print the job. If a queued job fails to print, remove it from the queue, update [update PreForm](/global/support/PreForm-Release-Notes/),and reupload the print job.
Additionally, when updating either PreForm or your printer's firmware, you may be required to update the other to maintain compatibility and be able to print. Keep both PreForm and your printer's firmware fully up to date for best results
If the problem persists after reuploading your print job, contact [Formlabs Support](https://support.formlabs.com/s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/).

### Supports not generating

The most likely reason supports will not generate is out-of-date graphics card drivers. Contact your computer manufacturer to update these and then resume with support structure generation.

### Updating firmware and software

Ensure you are using the latest firmware and software versions available.
To view the currently installed version of PreForm:

- Open PreForm.
- Click **Help > About PreForm**.
- Check the support article [PreForm downloads and release notes](https://support.formlabs.com//s/article/PreForm-Release-Notes) to ensure you are running the latest version of PreForm.

> [Warning] **Tip:**
> 
> PreForm automatically prompts an update if a new firmware version is available. If an automatic update is unavailable, [perform a manual firmware update](https://support.formlabs.com//s/article/Updating-Form-2-Firmware).

To view the firmware version currently installed on your printer:

- On your printer's touchscreen, tap **Settings**.
- View installed firmware:
 
- On a Formlabs LFS printer (Form 3 or later), tap **Settings > System > Printer Info**.
- On a Form 2, tap **Your Printer > Settings > Printer Info**.

- Check the support article [Firmware downloads and release notes](https://support.formlabs.com//s/article/Firmware-Release-Notes) to ensure you are running the latest version available.

> [Warning] **Tip:**
> 
> View the support article [Updating firmware for Formlabs SLA printers](https://support.formlabs.com//s/article/Updating-Form-2-Firmware) to learn more.

### Could not open DFU device

To correct this error:

- Ensure that a print is not currently in progress on your printer.
- Unplug the printer and wait 30 seconds.
- Plug the printer back in.
- [Save open files in PreForm as a FORM file](https://support.formlabs.com//s/article/Saving-changes-in-PreForm).
- Close PreForm.
- Re-open PreForm.

> [Warning] **Note:**
> 
> If PreForm continues to display **Could not open DFU device**, then the printer may be in DFU mode or your computer is not recognizing the printer. Contact [Formlabs Support](https://support.formlabs.com//s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/) for instructions on how to reload your firmware.

### Running in a virtual machine

We do not support running PreForm in a virtual machine. If you want to try running in a virtual machine, make sure you have 3D graphics acceleration turned on for best results.
To enable in VMWare:

- From the menu bar, click **Virtual Machine > Settings > Display**.
- Enable **Accelerate 3D graphics**.

> [Warning] **Note:**
> 
> The virtual machine must restart in order to make this change.

### Surface Pro installation

If you are experiencing an issue opening PreForm on your Microsoft Surface Pro:

- Update your operating system to Windows 8.1 or later.
- Update your graphics driver directly from the manufacturer's website (e.g., Intel), rather than using the Microsoft updates.

> [Warning] **Note:**
> 
> Future Microsoft updates may replace the manufacturer's drivers.

### FL0 generation failed

To correct this error:

- Clear disk space on your computer. 
- If your Windows username includes special characters such as accents or Unicode characters, create or log into an account that does not include those characters.

### Error 0x80070643 Setup Failed

**Error 0x80070643 Setup Failed** and the error message **"The feature you are trying to use is on a network resource that is unavailable."** indicate a corrupted or misplaced installation file on a Windows computer.

To correct this error:

- Run the Windows Program Install and Uninstall troubleshooter.
	

- Go to [Fix problems that block programs from being installed.](https://support.microsoft.com/en-us/topic/fix-problems-that-block-programs-from-being-installed-or-removed-cca7d1b6-65a9-3d98-426b-e9f927e1eb4d)

- Click **Download**.

- Click **Run** or **Open**. Follow the steps in the troubleshooter.

- Manually browse for the PreForm installation file.
	

- Click **Browse** in the error message box.

- Browse to the path where the .exe is located within the install source media.

- If the install package is missing, reinstall the [latest version of PreForm](/global/support/PreForm-Release-Notes/).

- Continue with the updated installation.

- Use the **Registry Editor** to rectify the installation source path.
	

- Search **REGEDIT** in the Windows search bar.

- Double click **Registry Editor**. The **Registry Editor** opens.

- Follow the path to HKEY_LOCAL_MACHINESOFTWAREClassesInstallerProducts

- Click on each Product until you find the PreForm installation file. Your PreForm installation file may have a different name than in the example.

- Right click the malfunctioning PreForm installation file. Select **Delete**. The computer deletes the malfunctioning PreForm installation file.

- Close the Registry Editor.

- Restart the computer.

- Install the [latest version of PreForm](/global/support/PreForm-Release-Notes/).

If the issue persists, contact [Microsoft Support](https://support.microsoft.com/en-us).

[IMG] https://formlabs-media.formlabs.com/filer_public/80/f3/80f3c79a-3c0f-434a-9bb1-de023fa9fedf/error_0x80070643.png

[IMG] https://formlabs-media.formlabs.com/filer_public/80/f3/80f3c79a-3c0f-434a-9bb1-de023fa9fedf/error_0x80070643.png

[IMG] https://formlabs-media.formlabs.com/filer_public/6c/2b/6c2b9db7-ee5d-43a5-8543-2d7de17cce84/error_0x80070643_delete_installation_file.png

[IMG] https://formlabs-media.formlabs.com/filer_public/6c/2b/6c2b9db7-ee5d-43a5-8543-2d7de17cce84/error_0x80070643_delete_installation_file.png

### Calibration step failed

A failed job upload with the message **Calibration step failed** generally indicates a connectivity problem. To resolve this issue:

- Uninstall and reinstall PreForm, then try again. If you have multiple versions of PreForm installed, uninstall all copies and then install the latest version.
- If you are trying to upload the job via Wi-Fi, try connecting to your printer via Ethernet or USB instead.

### Form 1+ appears disconnected

Sometimes PreForm’s orange **Print** button may display the disconnected USB icon even when your printer is connected and otherwise recognized as a device. This can happen if you have two instances of PreForm open.
To resolve:

- [Save your models as FORM files](https://support.formlabs.com//s/article/Saving-changes-in-PreForm).
- Close all instances of PreForm.
- Reopen a single instance of PreForm.

> [Warning] **Tip:**
> 
> If you cannot see a second instance of PreForm, open your task manager to check for other instances of PreForm running in the background. Close additional instances.

Alternatively, if you only have one instance of PreForm open, you can restart your Form 1+:

- Ensure that a print is not currently in progress on your printer.
- Disconnect the USB cable from your computer.
- Unplug the Form 1+ and wait 30 seconds.
- Plug the Form 1+ back in.
- Reconnect the USB cable into a different USB slot.

> [Warning] **Tip:**
> 
> If the printer remains **Disconnected** in PreForm, open your device manager to ensure that your computer is recognizing the Form 1+. If it is not recognized, uninstall and then reinstall PreForm.

