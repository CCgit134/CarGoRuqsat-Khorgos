# Sources

**Data**
1. CarGoRuqsat public booking registry (Реестр бронирований), checkpoint «Нур Жолы - Хоргос»: https://cgr.qoldau.kz/ru/registry/public-list
   Collected 2026-12-11 with collect_registry.py: every page for each slot date 2026-10-30 … 2026-12-10, 1.5 s pause between requests.
   Fields shown publicly: checkpoint, truck plate, slot date and hour, status. Plates were replaced by a salted hash during
   collection; the salt was random and not saved, so plates cannot be recovered.
2. Weather (context only): Iowa Environmental Mesonet, METAR archive for Almaty airport UAAA — https://mesonet.agron.iastate.edu/request/download.phtml (get_weather.py).

**Why the electronic queue is a problem** (accessed 2026-12-11)
3. Deputy request of M. Shynasilova (Ak Zhol) to the Minister of Transport, 2026-12-04, on problems of the electronic queue
   and passing of trucks across the Kazakhstan–China border — https://nomadkz.su/?a=3-202612040026
4. CarGoRuqsat statuses and rules: https://cgr.qoldau.kz/ru (sections «Вопросы и ответы», «Правовая база»).
