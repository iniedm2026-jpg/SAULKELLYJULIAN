# Troubleshooting connectivity on a Formlabs SLA printer

URL: https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/
Descripción SEO: If your Formlabs SLA printer is not connecting to the internet, follow these troubleshooting steps.
Tipo: support
Consultado: 2026-12-03


Networking issues can be challenging to troubleshoot. Each network is different, with its own configuration, firewall settings, VPNs, password and security options, anti-virus software settings, and restrictions.

If you are experiencing connectivity issues when trying to send print jobs to your printer, follow these steps first:

- Check that the printer and the computer running PreForm are on the same network.

- Select **Show All** in the **Choose Printer** menu in PreForm, in case your filter selections prevent your printer from being visible.

- Non-dental/medical printers, such as the Form 3, Form 3L, Form 4, and Form 4L, are only visible in the Standard Workspace. If you are using one of these printers, click **View > Choose Workspace** and select **Standard Workspace**.

- Ensure that [PreForm is up to date](/global/support/PreForm-Release-Notes/#latest).

- Check for [firmware updates](/global/support/Firmware-Release-Notes/) via your printer’s touchscreen and update if needed.

- Power cycle the printer.

- On the printer touchscreen, tap **Settings > Connectivity** to check the printer's IP address, and add it to PreForm manually.

- Try connecting to PreForm with a different computer.

- Check with your IT department, if applicable, to confirm the configuration of your network and any settings that may be interfering with connecting and detecting the printer:
	

- Firewalls

- VPNs

- Filtering and whitelists

- Password and security configurations

### Troubleshooting Wi-Fi connectivity

- Make sure the Wi-Fi router is on and connected.

- Power cycle the Wi-Fi router.

- Confirm that other devices can connect to the Wi-Fi network.

- If your printer has an external Wi-Fi antenna, make sure it is installed.

- PreForm 3.57.2 or earlier: Ensure Bonjour is properly installed and up to date. It comes with MacOS but may need to be installed separately on Windows machines. For instructions on installing and updating Bonjour, see the Apple support article [Download Bonjour Print Services for Windows](https://support.apple.com/kb/DL999).

- [Assign the printer a static IP address](/global/support/Connecting-Formlabs-SLA-printers/).

- Try uploading a file to the printer over the Wi-Fi network using another computer. This step helps figure out if the issue is with the network or the individual computer.

- Ping the printer using the computer that is running PreForm.

**Windows**

	
		
- Go to **Start > Command Prompt** to open a Command Prompt window.
		
- In the command-line, type **ping** followed by the printer's IP address and hit enter.

**MacOS**

	
- Go to **Applications > Utilities > Terminal** to open a Terminal window.
	
- In the command-line, type **ping** followed by the printer's IP address and hit enter.

- If the computer is not able to ping, use a different computer to ping the printer. If no computer can ping the printer, there are security restrictions on your network preventing a connection.

- Inspect the internal Wi-Fi antenna on your printer following the steps in the guide:
	

- [Form 2](https://drive.google.com/open?id=13ZYC4-a9UHPv12mNULy3wGeN7sOk3kBa)

- [Form 3 generation](https://drive.google.com/open?id=1hbPFpBZIZAV883_6BI5kwS1Rjx4IMgju)

- [Form 3L generation](https://drive.google.com/open?id=1DCWT10Mt1DuTytni0Se3qHVWdDJwKem5)

- [Form 4 generation ](/global/support/Disabling-Wi-Fi-hardware-Form-4-generation/)

- [Form 4L generation](/global/support/Disabling-Wi-Fi-hardware-Form-4L-generation/)

- If the Wi-Fi antenna is disconnected, plug the Wi-Fi antenna cable into its connector on the System on Module (SOM). The Wi-Fi antenna cable should not be bundled with any other cables.

- **Form 4 or Form 4L generation:** If you still cannot establish a connection over Wi-Fi and cannot use a different connection method, you may need to replace the printer’s SOM. Replacement Form 4 and Form 4L generation SOMs are available for purchase on the Formlabs Store. Follow the appropriate guide for your printer to replace the component:
	

- Form 4 generation

- Form 4L generation

> [Warning] **Tip:**
> 
> To disconnect from a wireless network, tap **Settings > Connectivity > Wi-Fi**. Tap the connected network, then tap **Disconnect**. The printer disconnects from the network.
> 
> On Form 4 and Form 4L generation printers, tap **Settings > Connectivity > Wi-Fi**. Tap the connected network, then tap **Forget Network**. The printer disconnects from the network and you will need to re-enter the network password to reconnect in the future.

### Troubleshooting Ethernet connections

- Make sure the switch or router is on and connected.

- Check that your network speed matches the [printer’s requirements](/global/support/Connecting-Formlabs-SLA-printers/).

- Power cycle the switch or router.

- Confirm that other devices can connect to the network.

- PreForm 3.57.2 or earlier: Ensure Bonjour is properly installed and up to date. It comes with MacOS but may need to be installed separately on Windows machines. For instructions on installing and updating Bonjour, see the Apple support article [Download Bonjour Print Services for Windows](https://support.apple.com/kb/DL999).

- Check the Ethernet cable connected to the router. A blinking LED status light on the router port corresponding to the cable plugged into the printer indicates a successful network connection.

- Test the Ethernet cable. 
	

- Disconnect it from the printer and connect it to a computer. 

- Try using the computer to access the network via Ethernet. 

- If the computer is not able to access the network, an issue with the cable or port is likely. Try using a different Ethernet cable or port on the router.

- If the connection is successful, remove the cable end from the computer and reconnect it to the printer, then relaunch PreForm.

- Check the Ethernet port on the printer for resin contamination. If necessary, clean the port using cotton swabs and IPA. Allow the IPA to dry thoroughly before reconnecting the printer to the router.

- Ping the printer using the computer that is running PreForm.

**Windows**

	
		
- Go to **Start > Command Prompt** to open a Command Prompt window.
		
- In the command-line, type **ping** followed by the printer's IP address and hit enter.

**MacOS**

	
		
- Go to **Applications > Utilities > Terminal** to open a Terminal window.
		
- In the command-line, type ping followed by the printer's IP address and hit enter.

- If the computer is not able to ping, use a different computer to ping the printer. If no computer can ping the printer, there are security restrictions on your network preventing a connection.

- **Form 4 or Form 4L generation: **If you still cannot establish a connection over Ethernet and cannot use a different connection method, you may need to replace the printer’s motherboard. Replacement Form 4 and Form 4L generation motherboards are available for purchase on the [Formlabs Store](https://formlabs.com/global/store/parts/form-4-4l-motherboard/). Follow the appropriate guide for your printer to replace the component:
	

- Form 4 generation motherboard (post 2024-11-15)

- Form 4 generation motherboard (pre 2024-11-15)

- Form 4L generation motherboard

#### Form Auto

The Form Auto has an integrated Ethernet port that serves as a passthrough to the printer’s Ethernet port. If you are having trouble connecting to a Form Auto over Ethernet:

- Disconnect the Form Auto’s integrated Ethernet cable from the mounted printer.

- Connect directly to the printer via Ethernet.
	

- If you still cannot connect to the printer, follow the general Ethernet troubleshooting instructions above.

- If you can connect to the printer directly, continue.

- Try connecting a different Ethernet cable to the Form Auto.

- Replace the Form Auto’s Ethernet port. Follow the instructions in the guide _Replacing the Form Auto Ethernet port_ [[EN](https://drive.google.com/open?id=1lCSsBsW3FQ1CtTichMKrkUOBxchqmgAx&usp=drive_copy)] [[DE](https://drive.google.com/open?id=1ouOQEPNH1sxGhHl5kophqrPzX2awQ4RE&usp=drive_copy)] [[ES](https://drive.google.com/open?id=1QXC8K-JzVqAgSPERlsCtTUsdvO1VFgDk&usp=drive_copy)] [[FR](https://drive.google.com/open?id=1wynad0sMcMLktWCPo3xHf5iqSM909v6R&usp=drive_copy)] [[IT](https://drive.google.com/open?id=1i1UKodVeCQhL8mnkyfJRr113oYEEWc0R&usp=drive_copy)] [[JA](https://drive.google.com/open?id=1B_57r0hs6uBJq8lO10zdN_PE-fvqBsxf&usp=drive_copy)] [[ZH](https://drive.google.com/open?id=1qtvYj_RheIGjiDCFMGl4aa5GfULTK9yq&usp=drive_copy)]. Replacement Form Auto Ethernet ports are available for purchase on the [Formlabs Store](https://formlabs.com/global/store/parts/form-auto-ethernet-port/).

### Troubleshooting USB connections

- Try a different USB cable. If this does not resolve the issue, proceed.
	
- Check the USB port for resin contamination, and if necessary, clean the port using cotton swabs and IPA. Allow the IPA to dry thoroughly before reconnecting the printer.
	
- Check the list of USB drivers to see if the printer appears.

**Windows**

	Go to **Control Panel > System and Security > System > Device Manager**. The printer should appear under Universal Serial Bus devices.

**MacOS**

	Go to **Applications > Utilities > System Information**. The printer should appear under **USB**.

> [Warning] **Note:**
> 
> If the computer is running Windows 7 and cannot connect to a printer via USB, [download the USB drivers for PreForm](https://s3.amazonaws.com/FormlabsReleases/Release/3.4.0/Win7Driver_setup_3.4.0_release_origin_feature_PP-12442-driver-installer_build_134.exe).

- If the printer does not appear in the USB drivers list, you may need to download the latest USB drivers from the manufacturer's website.

#### Form 4 or Form 4L generation

If you still cannot establish a connection over USB and cannot use a different connection method, there may be an issue with the printer’s System on Module (SOM) or motherboard.

- Reseat the System on Module (SOM) following the instructions to replace the printer’s SOM.
	

- [Form 4 generation](/global/support/Replacing-the-Form-4-SOM/)

- [Form 4L generation](/global/support/Replacing-the-Form-4L-SOM/)

- If reseating the SOM does not resolve the issue, replace the printer’s motherboard. Replacement Form 4 and Form 4L generation motherboards are available for purchase on the Formlabs Store. Follow the appropriate guide for your printer to replace the component:
	

- [Form 4 generation motherboard (post 2024-11-15)](/global/support/Replacing-the-Form-4-motherboard-post-2024-11-15/)

- [Form 4 generation motherboard (pre 2024-11-15)](/global/support/Replacing-the-Form-4-motherboard-pre-2024-11-15/)

- [Form 4L generation motherboard](/global/support/Replacing-the-Form-4L-motherboard/)

### Submitting a support request

Before submitting a support request to [Formlabs Support](https://support.formlabs.com//s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/), please provide the following information to help us process your request as quickly as possible:

- Operating system and version

**Windows**

	
		
- Open the **Control Panel**.
		
- Click **System and Security**.
		
- Click **System**. Your Windows version is listed under the **Windows edition** section.

**MacOS**

	Go to the Apple menu in the corner of your screen and click **About This Mac**. The macOS name is displayed, followed by its version number.

- Printer serial name

- PreForm version - In the PreForm menu bar, click **Help > About PreForm**. The **About PreForm** window appears.

- Printer diagnostic log file
