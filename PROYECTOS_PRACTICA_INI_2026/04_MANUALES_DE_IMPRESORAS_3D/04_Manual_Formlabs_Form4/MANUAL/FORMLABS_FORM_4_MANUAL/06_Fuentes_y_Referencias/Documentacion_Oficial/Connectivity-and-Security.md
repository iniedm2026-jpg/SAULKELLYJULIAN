# Connectivity and security

URL: https://formlabs.com/global/support/Connectivity-and-Security/
Descripción SEO: An overview of the connectivity and security of Formlabs hardware and software, including Formlabs.com, Dashboard, printers, and PreForm.
Tipo: support
Consultado: 2026-12-03


This is an overview about the connectivity and security of Formlabs hardware and software. For full details on information collected by Formlabs please consult [Formlabs Privacy Policy](https://formlabs.com/global/support/privacy-policy/), or email questions to [privacy@formlabs.com](mailto:privacy@formlabs.com).

Formlabs operates multiple platforms that exchange data:

- Formlabs [website](https://formlabs.com) and [Dashboard](https://formlabs.com/global/dashboard/)

- Formlabs hardware

- Formlabs PreForm desktop print preparation software, [free for download](https://formlabs.com/global/software/)

Traffic is encrypted using industry standard 256-bit RSA encryption.

[IMG] https://formlabs-media.formlabs.com/filer_public/e9/65/e9654937-fbfe-438f-a34d-7c8ae92d2ee5/connectivity20and20security20diagram.jpg (alt: A diagram showing a visual representation of how PreForm, formlabs.com, and printers communicate.)

[IMG] https://formlabs-media.formlabs.com/filer_public/e9/65/e9654937-fbfe-438f-a34d-7c8ae92d2ee5/connectivity20and20security20diagram.jpg (alt: A diagram showing a visual representation of how PreForm, formlabs.com, and printers communicate.)

### Formlabs website and Dashboard

The [Formlabs website](https://formlabs.com/global/) offers information about products, the online store, and educational resources. [Dashboard](https://formlabs.com/global/dashboard) is an online tool for operators of Formlabs SLA printers to monitor the activities of their printers remotely. Once connected, Dashboard provides useful information about the status of current and past print jobs, material usage over time, and other useful statistics.
In order to activate Dashboard, each user must create a Formlabs account, connect a Formlabs device to the internet, and register each unit to Dashboard via the touchscreen interface. Please refer to the [Formlabs Privacy Policy](https://formlabs.com/global/support/privacy-policy/) for more information about what information is collected by Dashboard.
**Connectivity**
PreForm and Formlabs hardware communicate with Dashboard via port 443 (HTTPS), api.formlabs.com, and gateway.formlabs.com.
**Security**
The Formlabs website and Dashboard both use HTTPS URLs and are encrypted using industry standard 256-bit RSA encryption.
Formlabs stores data using Amazon Web Services (AWS). AWS stores data redundantly across multiple devices across multiple environmentally controlled facilities. AWS infrastructure and controls are subject to annual SAS-70 Type II audits and AWS information security management processes and controls have achieved ISO 27001 certification.
Please make sure not to block these on your firewall:

- api.formlabs.com
- gateway.formlabs.com
- *.amazonaws.com
- Full URLs on some of our services are dynamically allocated, so we cannot provide a list of exact FQDNs. Similarly, we do not have a list of fixed IP ranges.

### Formlabs devices

**Connectivity**

There are three options for connecting a computer to Formlabs devices:

- **Via USB, without network access of any kind.** Connect a computer running PreForm to your device with a USB cable to update firmware or, for a printer, to receive print jobs without using a network connection of any type.

- **With only local-area network (LAN) access. **Connect your device via Ethernet or Wi-Fi to a LAN. For printers, the local-area network option allows multiple computers running PreForm to connect and submit print jobs.

- **To an internet-connected LAN. **Formlabs hardware can be connected to a LAN with internet access. A Formlabs device must be connected to the internet to enable Dashboard connectivity and to enable firmware updates via the touchscreen.

Learn more about connecting your [SLA](https://support.formlabs.com//s/article/Connecting-Formlabs-SLA-printers) or [SLS](https://support.formlabs.com//s/article/Connecting-the-Fuse-1-and-Fuse-Sift-via-USB-Ethernet-or-Wi-Fi) device.

If enabled via the touchscreen settings, a Formlabs device sends performance data like laser calibrations and print success rates to help us troubleshoot issues and improve the functionality of Formlabs hardware.

**Security**

Formlabs hardware include the following security configuration:

- Encrypts all outside traffic via SSL.

- Firmware updates are signed and encrypted.

- Uses only a single port (35) to handle all print upload and device communication with PreForm.

- Uses industry standard multicast DNS for device discovery.

The printer synchronizes time through NTP (UDP port 123) with the following servers. Please make sure not to block these on your firewall:

- *.formlabs.pool.ntp.org
	

- At this time, Formlabs hardware cannot be configured to use a customer-managed internal NTP server.

- Full URLs on some of our services are dynamically allocated, so we cannot provide a list of exact FQDNs. Similarly, we do not have a list of fixed IP ranges.

Additional security notes and firewall requirements:

- Allow outbound connections to devices.formlabs.com on port 7422. This is required for real-time printer communication (NATS) and is being enabled across our printer lineup, so it should be added even if not every printer model uses it yet.

- To access a printer camera for live snapshots behind strict firewalls, allow outbound access to AWS Kinesis Video Streams (*.kinesisvideo.*.amazonaws.com, port 443) and Google STUN servers.

### PreForm desktop software

**Connectivity**
PreForm operates in the same three connectivity modes as Formlabs devices: without network access, via LAN, and via LAN with internet access. For network connected printers, PreForm communicates through port 35 and checks for updates on updates.formlabs.com via port 443.
PreForm includes the option to participate in a software quality improvement project which logs information for Formlabs to improve PreForm. Choose whether to contribute to the quality improvement project by accessing **Help > Help Improve PreForm...** in the PreForm menu bar. To contribute, PreForm must operate on an internet-connected computer.
If you opt to participate in PreForm quality improvement, PreForm sends usage data to Formlabs at the URL telemetry.formlabs.com. You can opt to send anonymized crash and usage information, which does not include 3D model data or personal information. You can also opt to upload FORM files to help improve Formlabs products, which may include protected information. Opt out of FORM file collection if your files could contain protected health information or information subject to export controls.
PreForm logs and reports three major events:

- When PreForm starts.
- When the user clicks a button.
- When a print job is sent to the printer.
New versions of printer firmware can be uploaded to the printer via PreForm. If PreForm is on an internet-connected computer, the software checks for new firmware via updates.formlabs.com. The specific URL for Form 2 firmware is updates.formlabs.com/latest/update-check-form-2-firmware-v2. The specific URL for PreForm updates is updates.formlabs.com/latest/update-check-preform-v2. If PreForm cannot connect to the internet, a new firmware version must be saved on a local disk and selected within PreForm in order to update.
**Security**
PreForm is distributed via a signed installer (for Windows) and signed app bundle (for Mac OS).
Please make sure not to block these on your firewall:

- updates.formlabs.com
- telemetry.formlabs.com
- Sentry ingestion endpoints, used for crash and bug tracking:
- *.ingest.sentry.io
- *.ingest.de.sentry.io
- *.ingest.us.sentry.io
- Full URLs on some of our services are dynamically allocated, so we cannot provide a list of exact FQDNs. Similarly, we do not have a list of fixed IP ranges. For more information on the IP ranges Sentry uses, see their [support page on the topic](https://docs.sentry.io/security-legal-pii/security/ip-ranges/).

**Automatic updates**
PreForm uses the Omaha Updater Service to automatically update the software, ensuring that users receive the latest features, improvements, and security patches. The Omaha service operates in the background to streamline the update process, allowing you to stay on the most up-to-date version of PreForm without manual intervention.
As part of this process, PreForm will make requests to the following URLs for update verification and download:

- https://formlabs-cdn.omaha-consulting.com
- https://omaha.formlabs.com
These URLs are used by the Omaha service to check for available updates and securely download the latest version of PreForm when necessary. It is important that the software can connect to this service to ensure that updates are applied promptly.
For network administrators and those with strict firewall policies, please ensure that outbound connections to these URLs are allowed for PreForm to function correctly and receive automatic updates.

### Remote printing

Formlabs printers have the ability to send a print job to a printer that is not connected to the same network.

> [Warning] **Note:**
> 
> Remote printing is only available on select Formlabs printers. Refer to the following support articles for more information:
> 
> - [Priming a printer and starting a remote print (Formlabs LFS printers)](https://support.formlabs.com//s/article/Starting-a-remote-print)
> - [Priming a printer and starting a remote print (SLS)](https://support.formlabs.com//s/article/Priming-a-printer-and-starting-a-remote-print-SLS)

**Connectivity**
PreForm, Formlabs printers, formlabs.com, and Amazon Web Services (AWS) servers all communicate via port 443 (HTTPS).

[IMG] https://formlabs-media.formlabs.com/filer_public/1e/3c/1e3c90da-c7aa-4e02-881b-3abc926079f4/remote-printing-connectivity.png (alt: A visual representation of how printers, formlabs.com, and AWS communicate over port 443.)

[IMG] https://formlabs-media.formlabs.com/filer_public/1e/3c/1e3c90da-c7aa-4e02-881b-3abc926079f4/remote-printing-connectivity.png (alt: A visual representation of how printers, formlabs.com, and AWS communicate over port 443.)

**Security**
All remote print jobs are stored on our private Formlabs AWS account. During transit, information is encrypted through HTTPS SSL before reaching our private account. Uploads and downloads are secured through signed, temporary, and single-use upload URLs.
Please make sure not to block these on your firewall:

- gateway.formlabs.com

[IMG] https://formlabs-media.formlabs.com/filer_public/20/12/20120cff-09a8-450c-b2c8-9ea75abc8613/remote-printing-security.png (alt: A visual representation of how a remote print is transferred between PreForm, formlabs.com, and AWS.)

[IMG] https://formlabs-media.formlabs.com/filer_public/20/12/20120cff-09a8-450c-b2c8-9ea75abc8613/remote-printing-security.png (alt: A visual representation of how a remote print is transferred between PreForm, formlabs.com, and AWS.)
