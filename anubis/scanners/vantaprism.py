import requests


def search_vantaprism(self, target):
  print("Searching VantaPrism")
  try:
    res = requests.get("https://api.vantaprism.io/v1/osint/domain",
                       params={"value": target}, timeout=30)
    # data is null when the domain is not found
    hosts = (res.json().get('data') or {}).get('subdomains', [])
  except Exception as e:
    self.handle_exception(e, "Error searching VantaPrism")
    return

  for domain in hosts:
    if not isinstance(domain, str):
      continue
    domain = domain.strip().lower()
    if domain.endswith("." + target) and domain not in self.domains:
      self.domains.append(domain)
      if self.options["--verbose"]:
        print("VantaPrism Found Domain:", domain)
