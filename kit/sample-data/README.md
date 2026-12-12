# Sample data: Example Agency (fictional)

`load_sample_data.py` loads a small, made-up agency into a **lab** NetBox so you can try every NSPM-19 script before you touch real data. Every name is invented, and every address comes from the RFC 5737 documentation ranges or private space.

It seeds realistic problems for the reports to find:

- addresses that discovery found but no one has classified
- an internet-facing cloud address outside the declared public space
- a router with SSH and SNMP reachable from the internet
- an OT gateway exposing Modbus and Telnet
- a database port on a public web server
- hardware and an operating system past end of support, with missing or late replacement dates
- a system whose components have inconsistent FIPS 199 categorizations

`sample-scan.xml` is fictional nmap output for trying `../import/nmap_to_netbox.py`.

```bash
export NETBOX_URL=http://localhost:8000 NETBOX_TOKEN=nbt_xxxx.yyyy
python3 ../bootstrap/nspm19_bootstrap.py
python3 load_sample_data.py
python3 ../import/nmap_to_netbox.py sample-scan.xml
```

Then upload `../scripts/nspm19.py`. Run **0. Sync discovered ports** with "Commit changes" checked, then run reports 1 through 6.
