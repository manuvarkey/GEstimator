/** Editable rich-text example with placeholders for estimate fields and author details. */
export const historyNotesStructure = `
<p><strong>Name of Work:</strong> {{ name_of_work }}<br>
<strong>Estimated Cost: {{ estimate_total }}</strong> <em>(incl. contingencies)</em><br>
<strong>Reference / Requisition:</strong> Enter A/A &amp; E/S or Client Requisition No. &amp; Date</p>
<p>Detailed estimate for the "{{ name_of_work }}" for the probable cost of {{ estimate_total }} <em>(incl. contingencies)</em>.</p>
<h3>History</h3>
<p>This detailed estimate amounting to <strong>{{ estimate_total }}</strong> has been framed for <strong>{{ name_of_work }}</strong> based on the requisition received from [Client / Competent Authority]. The work is necessary to [briefly state operational need / justification].</p>
<h3>Design &amp; Scope</h3>
<p>Following provisions are made in this estimate:</p>
<ol><li>Work group<ol><li>Provision</li></ol></li></ol>
<p>Enter any further explanation here.</p>
<h3>Basis of Rates</h3>
<ul>
<li><strong>Schedule of Rates:</strong> Based on <strong>DSR [Year]</strong> enhanced by the prevailing <strong>Building / Road Cost Index</strong> of <strong>[X]%</strong> for [Location].</li>
<li><strong>Non-Schedule (NS) Items:</strong> Based on prevailing local market rates supported by rate analysis.</li>
<li><strong>Contingencies:</strong> Provision of <strong>3% (or 5%)</strong> added to cover unforeseen items.</li>
</ul>
<h3>Execution &amp; Site Details</h3>
<table>
<tr><td><strong>Method of Execution</strong></td><td>By call of tenders (e-Tendering)</td></tr>
<tr><td><strong>Site / Land Availability</strong></td><td>Clear site is available / Hindrance-free</td></tr>
<tr><td><strong>Time Allowed for Completion</strong></td><td>Enter time allowed (e.g., 6 Months)</td></tr>
<tr><td><strong>Total Estimated Cost</strong></td><td><strong>{{ estimate_total }}</strong></td></tr>
</table>`;
