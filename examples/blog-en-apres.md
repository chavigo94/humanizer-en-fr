On 14 October, a routine migration deleted 2,310 customer records from our production database. We only noticed 47 minutes later, when a customer named Priya Raman wrote to support: "My whole order history is gone. Is this permanent?"

We restored 2,298 of the 2,310 records from our nightly backup within three hours. The remaining 12 had been created after that backup, and we could not recover them. We contacted all 12 customers individually. We may also have lost some support messages from that morning, but we have not been able to confirm this.

We now test every migration on a copy of production first, and one engineer signs off on each one. We also plan to move from nightly to hourly backups by January, unless storage costs turn out to be prohibitive.
