/** Optional editable Markdown structure with literal author details and captured estimate fields. */
export const historyNotesStructure = `
**Name of Work:** {{ name_of_work }}  
**Estimated Cost:** **{{ estimate_total }}** *(incl. contingencies)*
**Reference / Requisition:** Enter A/A & E/S or Client Requisition No. & Date
  
Detailed estimate for the "{{ name_of_work }}" for the probable cost of {{ estimate_total }} *(incl. contingencies)*.

### History
This detailed estimate amounting to **{{ estimate_total }}** has been framed for **{{ name_of_work }}** based on the requisition received from [Client / Competent Authority]. The work is necessary to [briefly state operational need / justification].

### Design & Scope
Following provisions are made in this estimate:
1. Work group
    1. Provision
Enter any further explanation here.

### Basis of Rates
- **Schedule of Rates:** Based on **DSR [Year]** enhanced by the prevailing **Building / Road Cost Index** of **[X]%** for [Location]*.
- **Non-Schedule (NS) Items:** Based on prevailing local market rates supported by rate analysis.
- **Contingencies:** Provision of **3% (or 5%)** added to cover unforeseen items.

### Execution & Site Details
| :--- | :--- |
| **Method of Execution** | By call of tenders (e-Tendering) |
| **Site / Land Availability** | Clear site is available / Hindrance-free |
| **Time Allowed for Completion** | Enter time allowed (e.g., 6 Months) |
| **Total Estimated Cost** | **{{ estimate_total }}** |
`;
