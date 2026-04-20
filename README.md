# Django Web Monitoring

Bu proýekt Django bilen ýazylan, Turkmençe interfeýsli web monitoring ulgamydyr.

## Esasy mümkinçilikler

- Sahypa goşmak, redaktirlemek, pozmak, aktiv/deaktiv etmek
- Awtomatik monitoring (`run_monitor` command)
- Her sahypa üçin aýratyn interval
- `UP/DOWN`, HTTP status code, response time barlagy
- Log we history saklamak
- Smart checking: bir gezek fail bolsa diňe log, birnäçe gezek yzygiderli fail bolsa `alert`
- HTML/CSS dashboard

## Işletmek

```powershell
.\env\Scripts\activate
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Awtomatik monitor:

```powershell
python manage.py run_monitor --sleep 5
```
