# Creating, Updating and Cancelling CAP Alerts

To create a CAP Alert access the CAP composing interface from the explorer menu as below and add a new cap alert page:

![CAP Explorer](../../_static/images/cap/cap_explorer.png "CAP Explorer")

------------------------------------------------------------------------

## Sections in the Alert Page and corresponding XML

The overall Document Object Model of an alert is as below:

![Alert DOM](../../_static/images/cap/dom.jpg "CAP Document Object Model")

### Alert Identification

It contains the following entities required for a valid CAP message:

- Sender ID(sender),
- Sent Dat/Time (sent),
- Message Status (status),
- Message Type (msgType),
- Scope(scope),
- Restriction (restriction),
- Addresses (addresses),
- Note (note),
- Reference IDs (references) and
- Incident ids (incidents).

The alert identifier is generated automatically and is not editable.

```{note}
Some fields are visible based on selection of different parameters.
```

![Alert Identification](../../_static/images/cap/alert_identification.png "Alert Identification section")

### Alert Information

Corresponds to the `<info>` element in the CAP message. The <info> entity specifies the alert's details. At least
one <info> block is required for an alert. If you support multiple languages, it is recommended that you use one <info>
block for each language for the same <alert> entity.:

A CAP message expects at least one `<info>` element to be present. Multiple `<info>` blocks should all have the
same `<category>` and `<event>` element values.

Each `Information` block contains the following elements:

- Langauge (langauge
- Event Category/Categories (category)
- Event Type (event)
- Response Type/Types (responseType)
- Urgency (urgency)
- Severity (severity)
- Certainty (certainty)
- Audience (audience)
- Event Code/Codes (eventCode)
- Effective Date/Time (effective)
- Onset Date/Time (onset)
- Expiration Date/Time (expires)
- Sender Name (senderName)
- Headline(headline)
- Event description (description)
- Instructions (instruction)
- Information URL (web),
- Contact Info (contact) and
- Parameter/Parameters(parameter)

![Alert Info](../../_static/images/cap/alert_info.png "Alert Info")

#### Alert Area

Information Entity that defines the geographic area to be notified. Multiple areas can be defined in the alert. Each
area contains the following elements:

- Area Description (areaDesc),
- Area Polygon/Polygons (polygon),
- Area Circle/Circles (circle),
- Area Geocode/Geocodes (geocode),
- Altitude (altitude),
- Ceiling (ceiling)

![Alert Area](../../_static/images/cap/alert_area_options.png "Alert Area section")

The Alert area input has 4 selector options:

- Admin Boundary (area is picked from predefined boundaries). To use this option, ensure that admin boundaries are
  initially loaded. Refer to [Setting up boundaries](./Setting-Boundaries.md) section.

![Alert Area boundary](../../_static/images/cap/alert_area_boundary.png "Alert Area section")

- Polygon (drawing a polygon). If you have not yet uploaded boundaries refer to [Setting boundaries Section](./Setting-Boundaries.md#setting-boundaries)

![Alert Area polygon](../../_static/images/cap/alert_area_polygon.png "Alert Area section")

- Circle (drawing a circle which specifies the latitude, longitude and radius)

![Alert Area circle](../../_static/images/cap/alert_area_circle.png "Alert Area section")

- Geocode (specifying area geocode name and value). Using this option presumes knowleged of the coding system

![Alert Area geocode](../../_static/images/cap/alert_area_geocode.png "Alert Area section")

#### Alert Resource

Entity that defines supplemental information related to an <info> object Multiple instances of this section are allowed.
It contains:

- Description (resourceDesc), MIME Type (mimeType), File Size (size), URI (uri), Dereferenced URI (derefUri) and
  Digest (digest)**

The Alert resource input has 2 selector options:

- File resource (takes in a file and description)

![Alert Resource](../../_static/images/cap/alert_resource_file.png "Alert Resource section")

- External resource

![Alert Resource](../../_static/images/cap/alert_resource_external.png "Alert Resource section")

#### Additional CAP Inputs

Addition alert information elements include parameters and event codes

### Incidents

This defines the reference incident to the current alert, if any.

![Alert Incidents](../../_static/images/cap/alert_incidents.png "Alert Incidents section")

---

## Updating and Cancelling Alerts
 
Once an alert with **Status** `Actual` has been published, it has already been sent out to the public and to any
systems that read your CAP feed. For this reason, a published alert is not changed in place. Instead, you correct,
extend or withdraw it by publishing a **new** alert that points back to the original one. This follows the
[CAP 1.2](http://docs.oasis-open.org/emergency/cap/v1.2/CAP-v1.2-os.html) standard, and it means that everyone who
received the original alert also receives the change.
 
```{note}
Published `Actual` alerts cannot be unpublished or deleted. If you try, you will see a message asking you to create a
new alert of Message Type `Cancel` or `Update` that references the original alert.
 
By default, published alerts also cannot be edited. Editing is only possible if your administrator has enabled the
`CAP_ALLOW_EDITING` setting, and even then an update or cancel message is the recommended way to change an alert, so
that downstream systems are informed.
```
 
![Warning shown when deleting a published alert](../../_static/images/cap/cap_delete_warning.png "Warning shown when deleting a published alert")
 
### Choosing the Message Type
 
The **Message Type** (`msgType`) field in the [Alert Identification](#alert-identification) section tells recipients what kind of message this is:
 
| Message Type | Use it when                                                                                              |
|--------------|----------------------------------------------------------------------------------------------------------|
| `Alert`      | You are issuing a new alert. This is the default.                                                        |
| `Update`     | The situation has changed and the earlier alert needs correcting or extending, e.g. a new expiry time, a change in severity, or a larger or smaller area. The update supersedes the alert(s) it references. |
| `Cancel`     | The earlier alert should be withdrawn, e.g. the hazard did not happen or no longer poses a threat.       |
 
When you select `Update` or `Cancel`, a **Reference Alerts** field appears. You must pick at least one earlier
alert here; the alert will not save without one.
 
![Message Type options](../../_static/images/cap/cap_msgtype_options.png "Message Type options")
 
### Referencing the earlier alert
 
In the **Reference Alerts** field, click the **+** button to add a **Reference Alert**, then click
**Choose a page (CAP Alert)** and select the alert you are updating or cancelling. Alerts are listed by status, sent
time and title, for example *Actual - 2026-12-01 15:06 - Heavy Rainfall Warning*. To reference more than one alert,
for example to cancel several related alerts with a single message, click **+** again.
 
![Reference Alerts field with an alert selected](../../_static/images/cap/cap_reference_alerts.png "Reference Alerts field with an alert selected")
 
When the alert is published, each reference is written into the `<references>` element of the CAP XML, in the form
`sender,identifier,sent` of the referenced alert, as required by the CAP standard. You do not need to type this
yourself.
 
The following rules apply:
 
- An alert cannot reference itself.
- The same alert cannot be selected more than once.
- Only reference alerts that have already been published. Recipients can only match a reference to an alert they have
  received.
If you save an `Update` or `Cancel` without a reference, the form shows an error under **Reference Alerts**:
 
![Error shown when no reference alert is selected](../../_static/images/cap/cap_reference_error.png "Error shown when no reference alert is selected")
 
### Updating an alert
 
The quickest way to create an update is to copy the original alert, so that the area, event and other details are
already filled in:
 
1. Open **CAP Alerts** from the admin menu and click **Copy** next to the alert you want to update.

   ![Copy button in the CAP Alerts list](../../_static/images/cap/cap_copy_alert.png "Copy button in the CAP Alerts list")

2. Enter a **New title** (for example, add "UPDATE:" to the start of the original title). Leave **New slug** and
   **New parent page** as they are, and click **Copy this page**. A new **draft** alert opens for editing. The
   original alert is not affected.

   ![Copy alert form](../../_static/images/cap/cap_copy_form.png "Copy alert form")

3. In **Alert Identification**, set **Message Type** to `Update`.

4. In **Reference Alerts**, add the original alert.

5. Edit the **Alert Information** to reflect the new situation, such as the headline, description, instructions,
   severity, urgency, certainty and alert area.

6. Review the **Effective**, **Onset** and **Expires** dates and times. They are copied from the original alert and
   are not updated automatically, so set them for the new situation. **Expires** must be later than **Effective** and
   **Onset**, and an alert whose expiry time has already passed will not appear among the active alerts.

7. Preview the alert, then save it and publish it (or submit it for approval) as you would a new alert. See
   [Composer and Approver](./Composer-and-Approver.md).
You can also create an update from scratch by clicking **Add CAP Alert** and following steps 3 to 7.
 
```{note}
If the original alert has more than one **Alert Information** block (for example, one per language), update every
block so that all languages carry the same information.
```
 
On the website, the update's alert page shows the message *"This alert updates the previously published alerts
below"*, followed by a link to each referenced alert.
 
![Update alert page with link to the original alert](../../_static/images/cap/cap_update_detail.png "Update alert page with link to the original alert")
 
```{note}
Publishing an update does not remove the original alert from the website. The original alert stays in the list of
alerts and on the active alerts map until its own expiry time. If the update shortens or replaces the original alert
entirely, consider whether a `Cancel` message is more appropriate for the original.
```
 
### Cancelling an alert
 
1. Copy the alert you want to cancel, as described in steps 1 and 2 above, or click **Add CAP Alert**.

2. In **Alert Identification**, set **Message Type** to `Cancel`.

3. In **Reference Alerts**, add the alert(s) you are cancelling.

   ![Cancel alert with a reference alert selected](../../_static/images/cap/cap_cancel_references.png "Cancel alert with a reference alert selected")

4. In **Alert Information**, explain the cancellation in the **Headline**, **Description** and **Instructions**, for
   example *"The heavy rainfall warning issued at 06:00 is cancelled."* Consider setting **Response Type** to
   `All Clear`, which in CAP means the event no longer poses a threat.

5. Set the **Effective** and **Expires** dates and times for the cancel message. The cancel message itself is listed
   among the active alerts until it expires, so give it a short expiry time, such as a few hours.

6. Preview, save and publish (or submit for approval).

Once a cancel message with **Status** `Actual` and **Scope** `Public` is published, the alerts it references are
removed from the list of alerts, the active alerts map and the CAP RSS feed. The cancel message itself is shown in
their place, with the message *"This alert cancels the previously published alerts below"* and links to the cancelled
alerts. The cancelled alerts' own pages and XML remain available at their original addresses, so that existing links
keep working.
 
![Cancel alert page with link to the cancelled alert](../../_static/images/cap/cap_cancel_detail.png "Cancel alert page with link to the cancelled alert")
 
### Checking the result
 
After publishing, open the new alert's page on the website and click the **CAP XML** button next to the share
buttons. Check that:
 
- `<msgType>` is `Update` or `Cancel`, and
- `<references>` contains one entry for each alert you referenced.

![XML page showing 'Update'](../../_static/images/cap/cap_alert_update_xml_references.png "XML page showing 'Update'")

![XML page showing 'Cancel'](../../_static/images/cap/cap_alert_cancel_xml_references.png "XML page showing 'Cancel'")