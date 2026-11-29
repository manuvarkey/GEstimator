/** Optional editable Markdown structure with literal author details and captured estimate fields. */
export const historyNotesStructure = `::: center
## HISTORY SHEET OF ESTIMATE
{{ organization }}
:::

| Field | Details | Field | Details |
| --- | --- | --- | --- |
| State | Enter state | Division | Enter division |
| Branch | Enter branch | Sub Division | Enter subdivision |

| Field | Details |
| --- | --- |
| Name of work | {{ name_of_work }} |
| Head of account | Enter head of account |

Detailed estimate for {{ name_of_work }} for the probable cost of {{ estimate_total }}.

::: center
### REPORT
:::

### DESIGN & SCOPE

Following provisions are made in this estimate:

1. Work group
   1. Provision

Enter any further explanation here.

### DETAILS OF MEASUREMENTS

As per attached sheets.

### ABSTRACT OF COST

As per attached sheets.

| Field | Details |
| --- | --- |
| Method | Enter method |
| Rate basis | Enter rate basis |
| Cost | {{ estimate_total }} |
| Time allowed | Enter time allowed |

::: right
Name
Designation
:::`;
