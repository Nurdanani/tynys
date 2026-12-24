"""All texts shown to users, in English (en), Russian (ru) and Kazakh (kk).

S maps a key to a tuple (en, ru, kk). tests/test_i18n.py checks that every key has all three
languages and that placeholders such as {pm25} are the same in each language.
Kazakh texts were written by the project team's assistant and must be proofread by a native speaker.
"""
from .config import DEFAULT_LANG, LANGS

S = {}


def _(key, en, ru, kk):
    S[key] = (en, ru, kk)


# ---------------------------------------------------------------- interface
_("ui.title", "Tynys: air and health in Almaty", "Tynys: воздух и здоровье в Алматы", "Tynys: Алматыдағы ауа және денсаулық")
_("ui.subtitle", "PM2.5 forecast for tomorrow and your personal health risk",
  "Прогноз PM2.5 на завтра и ваш личный риск для здоровья", "Ертеңгі PM2.5 болжамы және денсаулығыңызға төнетін жеке қауіп")
_("ui.age", "Age", "Возраст", "Жасыңыз")
_("ui.pregnant", "Pregnant", "Беременность", "Жүктілік")
_("ui.heart", "Heart disease or high blood pressure", "Болезни сердца или высокое давление", "Жүрек аурулары немесе жоғары қан қысымы")
_("ui.lung", "Lung disease or asthma", "Болезни лёгких или астма", "Өкпе аурулары немесе демікпе")
_("ui.diabetes", "Diabetes", "Сахарный диабет", "Қант диабеті")
_("ui.allergies", "Allergic disease", "Аллергическое заболевание", "Аллергиялық ауру")
_("ui.surgery", "Operation in the last 3 months", "Операция за последние 3 месяца", "Соңғы 3 айдағы операция")
_("ui.medication", "I take regular medicines prescribed by a doctor", "Я регулярно принимаю лекарства по назначению врача", "Дәрігер тағайындаған дәрілерді үнемі қабылдаймын")
_("ui.outdoor", "I plan to be active outdoors today", "Планирую активность на улице сегодня", "Бүгін далада белсенді болуды жоспарлап отырмын")
_("ui.children", "I look after children", "Я забочусь о детях", "Мен балаларға қамқорлық жасаймын")
_("ui.feeling_fine", "Fine", "Нормально", "Жақсы")
_("ui.feeling_worried", "A bit worried", "Немного переживаю", "Сәл уайымдаймын")
_("ui.feeling_stressed", "Stressed or anxious", "Испытываю стресс или тревогу", "Күйзеліс не мазасыздық сезінемін")
_("ui.privacy", "Your answers are used only for this calculation and are not stored.",
  "Ваши ответы используются только для этого расчёта и не сохраняются.", "Жауаптарыңыз тек осы есептеу үшін қолданылады және сақталмайды.")
_("ui.btn", "Show my risk", "Показать мой риск", "Қаупімді көрсету")
_("ui.loading", "Loading stations...", "Загрузка станций...", "Станциялар жүктелуде...")
_("ui.selected", "Selected: {name}. Press «Show my risk».", "Выбрано: {name}. Нажмите «Показать мой риск».", "Таңдалды: {name}. «Қаупімді көрсету» батырмасын басыңыз.")
_("ui.press_btn", "Press «Show my risk».", "Нажмите «Показать мой риск».", "«Қаупімді көрсету» батырмасын басыңыз.")
_("ui.enter_age", "Enter an age from 0 to 120", "Введите возраст от 0 до 120", "Жасты 0-ден 120-ға дейін енгізіңіз")
_("ui.calculating", "Calculating...", "Считаем...", "Есептелуде...")
_("ui.forecast_for", "Forecast for {time}.", "Прогноз на {time}.", "Болжам уақыты: {time}.")
_("ui.choose_point", "Choose a point on the map and press the button again.", "Выберите точку на карте и нажмите кнопку ещё раз.", "Картадан нүктені таңдап, батырманы қайта басыңыз.")
_("ui.pm_now", "PM2.5 now", "PM2.5 сейчас", "PM2.5 қазір")
_("ui.why_score", "Why this score", "Почему такая оценка", "Неліктен осындай баға")
_("ui.advice", "What to do", "Что делать", "Не істеу керек")
_("ui.personal_title", "For your health conditions", "Для ваших особенностей здоровья", "Денсаулық ерекшеліктеріңізге арналған")
_("ui.personal_none", "No extra steps for this condition at today's forecast level.",
  "При таком прогнозе дополнительных мер для этого состояния нет.", "Мұндай болжам кезінде бұл жағдайға қосымша шара жоқ.")
_("ui.general_advice", "General advice", "Общие советы", "Жалпы кеңестер")
_("ui.sources", "Sources", "Источники", "Дереккөздер")
_("ui.no_link", "no web page", "нет страницы", "веб-бет жоқ")
_("ui.score_unit", "out of 100", "из 100", "100-ден")
_("ui.legend_title", "Your risk", "Ваш риск", "Сіздің қауіпіңіз")
_("ui.forecast_24h", "forecast for 24 h", "прогноз на 24 ч", "24 сағатқа болжам")
_("ui.step_where", "Where are you?", "Где вы?", "Сіз қайдасыз?")
_("ui.use_location", "Use my location", "Моё местоположение", "Менің орналасқан жерім")
_("ui.or_click", "or click a point on the map", "или нажмите на точку на карте", "немесе картадан нүктені басыңыз")
_("ui.locating", "Finding your location...", "Определяем местоположение...", "Орналасқан жеріңіз анықталуда...")
_("ui.loc_denied", "Location is not available. Click on the map instead.", "Не удалось определить местоположение. Нажмите на карту.", "Орналасқан жерді анықтау мүмкін болмады. Картаны басыңыз.")
_("ui.point_set", "Your point is set. Now tell us about yourself.", "Точка выбрана. Теперь расскажите о себе.", "Нүкте таңдалды. Енді өзіңіз туралы айтыңыз.")
_("ui.nearest", "Nearest station: {name}, {km} km away.", "Ближайшая станция: {name}, {km} км.", "Ең жақын станция: {name}, {km} км.")
_("ui.far_warning", "This point is far from the stations, so the result is less reliable.", "Эта точка далеко от станций, поэтому результат менее надёжен.", "Бұл нүкте станциялардан алыс, сондықтан нәтиже сенімділеу емес.")
_("ui.your_point", "Your point", "Ваша точка", "Сіздің нүктеңіз")
_("ui.step_about", "About you", "О вас", "Сіз туралы")
_("ui.step_feel", "How do you feel?", "Как вы себя чувствуете?", "Өзіңізді қалай сезінесіз?")
_("ui.tab_compare", "Compare people", "Сравнить людей", "Адамдарды салыстыру")
_("ui.compare_title", "One air, different people", "Один воздух, разные люди", "Бір ауа, әртүрлі адамдар")
_("ui.compare_hint", "The same forecast gives different scores and advice, depending on who you are.",
  "Один и тот же прогноз даёт разную оценку и разные советы в зависимости от человека.",
  "Бірдей болжам адамға байланысты әртүрлі баға мен кеңес береді.")
_("ui.you", "You", "Вы", "Сіз")
_("ui.glow_note", "The coloured glow between stations is an approximation.", "Цветное свечение между станциями приблизительное.", "Станциялар арасындағы түсті жарқыл шамамен алынған.")
_("ui.intro", "Air in Almaty tomorrow, and what it means for you", "Воздух в Алматы завтра и что это значит для вас", "Ертеңгі Алматы ауасы және ол сіз үшін нені білдіреді")
_("ui.healthy_view", "Colours show a healthy adult until you press the button.", "Цвета показывают здорового взрослого, пока вы не нажмёте кнопку.", "Түймені баспайынша түстер дені сау ересек адамды көрсетеді.")

_("persona.healthy.name", "Healthy adult", "Здоровый взрослый", "Дені сау ересек")
_("persona.healthy.about", "30 years, no conditions", "30 лет, без заболеваний", "30 жас, ауруы жоқ")
_("persona.child.name", "Schoolchild", "Школьник", "Оқушы")
_("persona.child.about", "12 years, plays outdoors", "12 лет, играет на улице", "12 жас, далада ойнайды")
_("persona.pregnant.name", "Pregnant woman", "Беременная", "Жүкті әйел")
_("persona.pregnant.about", "28 years", "28 лет", "28 жас")
_("persona.older_heart.name", "Older person with heart disease", "Пожилой человек с болезнью сердца", "Жүрек ауруы бар егде адам")
_("persona.older_heart.about", "72 years, takes medicines", "72 года, принимает лекарства", "72 жас, дәрі қабылдайды")
_("persona.asthma.name", "Adult with asthma", "Взрослый с астмой", "Демікпесі бар ересек")
_("persona.asthma.about", "40 years, runs in the evening", "40 лет, бегает вечером", "40 жас, кешке жүгіреді")

# ---------------------------------------------------------------- levels, categories, groups
_("level.low", "Low", "Низкий", "Төмен")
_("level.moderate", "Moderate", "Умеренный", "Орташа")
_("level.elevated", "Elevated", "Повышенный", "Жоғарылаған")
_("level.high", "High", "Высокий", "Жоғары")
_("level.very_high", "Very high", "Очень высокий", "Өте жоғары")

_("cat.good", "Good", "Хорошее", "Жақсы")
_("cat.moderate", "Moderate", "Умеренное", "Орташа")
_("cat.sensitive", "Unhealthy for sensitive groups", "Вредно для чувствительных групп", "Сезімтал топтар үшін зиянды")
_("cat.unhealthy", "Unhealthy", "Вредно", "Зиянды")
_("cat.very_unhealthy", "Very unhealthy", "Очень вредно", "Өте зиянды")
_("cat.hazardous", "Hazardous", "Опасно", "Қауіпті")

_("group.child", "child or teenager", "ребёнок или подросток", "бала немесе жасөспірім")
_("group.older", "age 65 or older", "возраст 65 лет и старше", "65 жас және одан жоғары")
_("group.pregnant", "pregnancy", "беременность", "жүктілік")
_("group.heart", "heart disease or high blood pressure", "болезни сердца или высокое давление", "жүрек аурулары немесе жоғары қан қысымы")
_("group.lung", "lung disease or asthma", "болезни лёгких или астма", "өкпе аурулары немесе демікпе")
_("group.diabetes", "diabetes", "сахарный диабет", "қант диабеті")
_("group.allergies", "allergic disease", "аллергическое заболевание", "аллергиялық ауру")

# ---------------------------------------------------------------- why the score differs
_("reason.same", "You have no extra risk factors, so your score equals the general score for this air.",
  "У вас нет дополнительных факторов риска, поэтому ваша оценка равна общей оценке для этого воздуха.",
  "Сізде қосымша қауіп факторлары жоқ, сондықтан бағаңыз осы ауаның жалпы бағасына тең.")
_("reason.groups", "You belong to a group that is more sensitive to polluted air: {groups}. Public guidance asks such people to take more care, so your score is higher than for a healthy adult.",
  "Вы относитесь к группе, более чувствительной к загрязнённому воздуху: {groups}. Рекомендации просят таких людей быть внимательнее, поэтому ваша оценка выше, чем у здорового взрослого.",
  "Сіз ластанған ауаға сезімталдау топқа жатасыз: {groups}. Ұсынымдар мұндай адамдарға ерекше мұқият болуды ұсынады, сондықтан бағаңыз дені сау ересек адамнан жоғары.")
_("reason.outdoor", "Being active outdoors means you breathe more polluted air, so your score is higher.",
  "Активность на улице означает, что вы вдыхаете больше загрязнённого воздуха, поэтому оценка выше.",
  "Далада белсенді болсаңыз, ластанған ауаны көбірек жұтасыз, сондықтан баға жоғары.")
_("reason.multi", "Several risk groups at once raise the score further.", "Сочетание нескольких групп риска повышает оценку ещё больше.", "Бірнеше қауіп тобының үйлесуі бағаны одан сайын жоғарылатады.")
_("reason.surgery", "Recovery after an operation raises the score.", "Восстановление после операции повышает оценку.", "Операциядан кейінгі қалпына келу бағаны жоғарылатады.")
_("reason.assumption", "How much each factor raises the score is an assumption of our team, not a medical measurement.",
  "На сколько каждый фактор повышает оценку, это допущение нашей команды, а не медицинское измерение.",
  "Әр фактордың бағаны қаншаға жоғарылатуы біздің топтың болжамы, медициналық өлшем емес.")

_("disclaimer", "This service gives general information based on a forecast. It does not diagnose, does not give treatment advice and does not replace a doctor or a psychologist. The risk score and the size of the increases are assumptions of the project team, not clinical values. Your answers are not stored.",
  "Сервис даёт общую информацию на основе прогноза. Он не ставит диагноз, не назначает лечение и не заменяет врача или психолога. Оценка риска и размер повышений это допущения команды проекта, а не клинические значения. Ваши ответы не сохраняются.",
  "Сервис болжам негізінде жалпы ақпарат береді. Ол диагноз қоймайды, емдеу тағайындамайды және дәрігерді не психологты алмастырмайды. Қауіп бағасы мен оның өсу мөлшері жоба тобының болжамдары, клиникалық мәндер емес. Жауаптарыңыз сақталмайды.")

# ---------------------------------------------------------------- advice
_("advice.good_day", "Air quality is expected to be good. A good day to be outdoors.",
  "Ожидается хорошее качество воздуха. Хороший день для прогулок.", "Ауа сапасы жақсы болады деп күтілуде. Далада жүруге қолайлы күн.")
_("advice.moderate_all", "Air quality is acceptable. If you are unusually sensitive and notice cough or shortness of breath, make outdoor activity shorter and lighter.",
  "Качество воздуха приемлемое. Если вы очень чувствительны и замечаете кашель или одышку, сократите и облегчите нагрузку на улице.",
  "Ауа сапасы қанағаттанарлық. Егер сіз өте сезімталсыз және жөтел не ентігу байқасаңыз, далада жүруді қысқартып, жүктемені жеңілдетіңіз.")
_("advice.who_exceed", "The forecast PM2.5 is {pm25} ug/m3, about {ratio} times the WHO guideline for 24 hours (15 ug/m3).",
  "Прогноз PM2.5: {pm25} мкг/м3, это примерно в {ratio} раза выше рекомендации ВОЗ за 24 часа (15 мкг/м3).",
  "PM2.5 болжамы: {pm25} мкг/м3, бұл ДДҰ-ның 24 сағаттық нұсқауынан (15 мкг/м3) шамамен {ratio} есе жоғары.")
_("advice.limit_time_outdoors", "Spend less time outdoors, especially near busy roads and other sources of pollution.",
  "Сократите время на улице, особенно рядом с автотрассами и другими источниками загрязнения.",
  "Далада жүру уақытын қысқартыңыз, әсіресе автожолдар мен басқа ластану көздерінің жанында.")
_("advice.limit_exertion", "Limit physical exertion outdoors. Where possible, exercise indoors.",
  "Ограничьте физическую нагрузку на улице. По возможности тренируйтесь в помещении.", "Далада дене жүктемесін шектеңіз. Мүмкін болса, жаттығуды үй ішінде жасаңыз.")
_("advice.no_outdoor_sport", "Do not exercise outdoors. Move workouts and sport indoors.",
  "Не занимайтесь спортом на улице. Перенесите тренировки в помещение.", "Далада спортпен айналыспаңыз. Жаттығуды үй ішіне ауыстырыңыз.")
_("advice.stay_in_very_high", "Avoid walking outside: polluted air can provoke attacks of heart and breathing diseases. Stay indoors with the windows closed.",
  "Избегайте прогулок: загрязнённый воздух может спровоцировать обострение болезней сердца и дыхательной системы. Оставайтесь в помещении с закрытыми окнами.",
  "Серуеннен аулақ болыңыз: ластанған ауа жүрек және тыныс алу ауруларының асқынуын туғызуы мүмкін. Терезелерді жауып, үйде болыңыз.")
_("advice.child_no_long_walks", "Children should not take long walks outdoors. Choose activities at home or in a place with cleaner indoor air.",
  "Детям не стоит долго гулять на улице. Выбирайте занятия дома или в месте с более чистым воздухом в помещении.",
  "Балалар далада ұзақ серуендемегені жөн. Үйде немесе ауасы тазарақ жабық орындарда айналысқан дұрыс.")
_("advice.child_stay_in", "Children should not go out onto the street while the air is this polluted.",
  "Детям не следует выходить на улицу, пока воздух так загрязнён.", "Ауа осыншалық ластанған кезде балалар далаға шықпағаны жөн.")
_("advice.pregnant_no_long_walks", "Avoid long walks outdoors during pregnancy.",
  "Во время беременности откажитесь от долгих прогулок на улице.", "Жүктілік кезінде далада ұзақ серуендеуден бас тартыңыз.")
_("advice.pregnant_stay_in", "Pregnant women should not go out onto the street while the air is this polluted.",
  "Беременным не следует выходить на улицу, пока воздух так загрязнён.", "Ауа осыншалық ластанған кезде жүкті әйелдер далаға шықпағаны жөн.")
_("advice.older_limit", "Older adults are more sensitive to polluted air because of a higher risk of heart and lung disease. Limit time outdoors.",
  "Пожилые люди более чувствительны к загрязнённому воздуху из-за повышенного риска болезней сердца и лёгких. Ограничьте время на улице.",
  "Егде жастағы адамдар жүрек және өкпе ауруларының қаупі жоғары болғандықтан ластанған ауаға сезімталдау. Далада жүру уақытын шектеңіз.")
_("advice.windows_closed", "Keep windows and doors closed, especially at night and in the early morning.",
  "Держите окна и двери закрытыми, особенно ночью и рано утром.", "Терезелер мен есіктерді жауып ұстаңыз, әсіресе түнде және таңертең ерте.")
_("advice.indoor_air", "Use an air conditioner with a clean filter or an air purifier, if you have one, so that outdoor pollution does not get in.",
  "Если есть, включите кондиционер с чистым фильтром или очиститель воздуха: так наружное загрязнение не попадёт в помещение.",
  "Егер бар болса, сүзгісі таза кондиционерді немесе ауа тазартқышты қосыңыз: сонда сыртқы ластану бөлмеге кірмейді.")
_("advice.damp_cloth_water", "Hang a damp cloth over windows and vents and change it from time to time. Put containers of water in the rooms and do wet cleaning.",
  "Завесьте окна и форточки влажной тканью и периодически меняйте её. Поставьте в комнатах ёмкости с водой и делайте влажную уборку.",
  "Терезелер мен желдеткіштерді дымқыл матамен жауып, оны мезгіл-мезгіл ауыстырып тұрыңыз. Бөлмелерге су құйылған ыдыс қойып, дымқыл жинау жасаңыз.")
_("advice.no_indoor_sources", "Avoid things that add pollution indoors: burning candles, fireplaces and gas stoves. Vacuuming lifts dust. Smoking pollutes the air even more.",
  "Избегайте всего, что загрязняет воздух в помещении: свечи, камины, газовые плиты. Пылесос поднимает пыль. Курение загрязняет воздух ещё сильнее.",
  "Үй ішіндегі ауаны ластайтын әрекеттерден аулақ болыңыз: шам жағу, камин, газ плитасы. Шаңсорғыш шаңды көтереді. Темекі шегу ауаны одан сайын ластайды.")
_("advice.car", "In the car, use the air conditioner with the windows closed. Never run a car engine in a closed garage.",
  "В машине включайте кондиционер и держите окна закрытыми. Никогда не оставляйте двигатель работающим в закрытом гараже.",
  "Көлікте терезелерді жауып, кондиционерді қосыңыз. Жабық гаражда қозғалтқышты ешқашан қосулы қалдырмаңыз.")
_("advice.fluids", "Drink enough fluids: the ministry advises 2-3 litres a day for adults (water, unsweetened herbal tea, green tea). If your doctor limits your fluids, follow your doctor.",
  "Пейте достаточно жидкости: Минздрав советует взрослым 2-3 литра в сутки (вода, несладкие травяные отвары, зелёный чай). Если врач ограничил вам жидкость, следуйте его указаниям.",
  "Сұйықтықты жеткілікті ішіңіз: министрлік ересектерге тәулігіне 2-3 литр ұсынады (су, тәттілендірілмеген шөп қайнатпасы, жасыл шай). Егер дәрігер сұйықтықты шектесе, дәрігердің нұсқауын орындаңыз.")
_("advice.fluids_child", "Give young children plain boiled water. Breastfed babies may need to be fed more often.",
  "Маленьким детям давайте обычную кипячёную воду. Грудным детям может понадобиться более частое кормление.",
  "Кішкентай балаларға қарапайым қайнатылған су беріңіз. Емшектегі балаларды жиі емізу қажет болуы мүмкін.")
_("advice.mask", "If you have to go out, consider a tight-fitting respirator mask (FFP2 or N95).",
  "Если выходить необходимо, рассмотрите плотно прилегающий респиратор (FFP2 или N95).",
  "Егер далаға шығу қажет болса, бетке тығыз жабысатын респиратор (FFP2 немесе N95) киіп шығуды қарастырыңыз.")
_("advice.daytime_hours", "In our data PM2.5 is usually highest in the evening (around 20:00) and lowest between about 05:00 and 15:00. If you can choose, go out in the daytime.",
  "По нашим данным PM2.5 обычно выше всего вечером (около 20:00) и ниже всего примерно с 05:00 до 15:00. Если есть выбор, выходите днём.",
  "Біздің деректер бойынша PM2.5 әдетте кешке (шамамен 20:00) ең жоғары, ал 05:00-ден 15:00-ге дейін ең төмен. Таңдау мүмкіндігі болса, күндіз шығыңыз.")
_("advice.outdoor_plan", "You plan to be active outdoors: move it indoors or to a cleaner time of day (see the hint about daytime hours).",
  "Вы планируете активность на улице: перенесите её в помещение или на более чистое время суток (см. подсказку про дневные часы).",
  "Сіз далада белсенді болуды жоспарлап отырсыз: оны үй ішіне немесе ауасы тазарақ уақытқа ауыстырыңыз (күндізгі сағаттар туралы кеңесті қараңыз).")
_("advice.chronic_meds", "If you go out, take with you the medicines recommended by your doctor.",
  "Выходя на улицу, берите с собой лекарства, рекомендованные врачом.", "Далаға шыққанда дәрігер ұсынған дәрілерді қасыңызға алыңыз.")
_("advice.chronic_bp", "Measure your blood pressure at least twice a day. If it stays high, see a doctor.",
  "Измеряйте артериальное давление не менее 2 раз в день. Если оно остаётся высоким, обратитесь к врачу.",
  "Қан қысымын күніне кемінде 2 рет өлшеңіз. Егер ол жоғары күйінде қалса, дәрігерге қаралыңыз.")
_("advice.chronic_follow_doctor", "Follow strictly the treatment your doctor has prescribed.",
  "Строго выполняйте назначения лечащего врача.", "Емдеуші дәрігердің тағайындауларын қатаң орындаңыз.")
_("advice.no_self_change", "Do not change the doses of your medicines on your own: talk to your doctor first.",
  "Не меняйте дозы лекарств самостоятельно: сначала поговорите с врачом.", "Дәрі дозасын өз бетіңізше өзгертпеңіз: алдымен дәрігермен сөйлесіңіз.")
_("advice.asthma_plan", "If you have asthma, follow the action plan from your doctor and keep your quick-relief inhaler within reach.",
  "Если у вас астма, следуйте плану действий от врача и держите ингалятор для быстрого облегчения под рукой.",
  "Демікпе болса, дәрігердің әрекет жоспарын орындап, жедел көмек ингаляторын қол жетерлік жерде ұстаңыз.")
_("advice.heart_symptoms", "Palpitations, shortness of breath or unusual tiredness can be warning signs. Contact your doctor.",
  "Сердцебиение, одышка или необычная усталость могут быть тревожными признаками. Обратитесь к врачу.",
  "Жүрек қағуы, ентігу немесе әдеттен тыс шаршау ескерту белгілері болуы мүмкін. Дәрігерге қаралыңыз.")
_("advice.surgery_doctor", "After an operation, ask your doctor how long you may stay outdoors on days with polluted air and follow your recovery plan.",
  "После операции спросите врача, сколько времени можно находиться на улице в дни с загрязнённым воздухом, и следуйте плану восстановления.",
  "Операциядан кейін ластанған ауа күндері далада қанша уақыт болуға болатынын дәрігерден сұраңыз және қалпына келу жоспарын орындаңыз.")
_("advice.first_signs_help", "At the first signs of feeling unwell, get medical help straight away.",
  "При первых признаках недомогания сразу обратитесь за медицинской помощью.", "Алғашқы бейберекет сезім белгілері байқалса, дереу медициналық көмекке жүгініңіз.")
_("advice.emergency", "For chest pain, severe shortness of breath or fainting, call an ambulance (103) or the emergency number 112.",
  "При боли в груди, сильной одышке или обмороке вызывайте скорую помощь (103) или службу спасения 112.",
  "Кеудедегі ауырсыну, қатты ентігу немесе естен тану кезінде жедел жәрдем (103) немесе 112 нөміріне қоңырау шалыңыз.")

_("advice.lung_watch",
  "With asthma or another lung disease, watch for coughing and shortness of breath. Make outdoor activity shorter and less intense.",
  "При астме и других болезнях лёгких следите за кашлем и одышкой. Сделайте нагрузку на улице короче и легче.",
  "Демікпе немесе өкпенің басқа ауруы болса, жөтел мен ентігуді қадағалаңыз. Даладағы жүктемені қысқартып, жеңілдетіңіз.")
_("advice.heart_watch",
  "With heart disease or high blood pressure, watch how you feel. If you notice palpitations, shortness of breath or unusual tiredness, contact your doctor.",
  "При болезнях сердца или высоком давлении следите за самочувствием. Если появились сердцебиение, одышка или необычная усталость, обратитесь к врачу.",
  "Жүрек ауруы немесе жоғары қан қысымы болса, көңіл-күйіңізді қадағалаңыз. Жүрек қағуы, ентігу не әдеттен тыс шаршау байқалса, дәрігерге қаралыңыз.")
_("advice.diabetes_care",
  "Diabetes may make you more sensitive to polluted air, partly because of the heart. Lower your outdoor activity, contact your doctor if you notice palpitations, shortness of breath or unusual tiredness, and keep checking your blood sugar as your doctor advised.",
  "При диабете чувствительность к загрязнённому воздуху может быть выше, в том числе из-за нагрузки на сердце. Снизьте активность на улице, при сердцебиении, одышке или необычной усталости обратитесь к врачу и контролируйте сахар крови так, как рекомендовал врач.",
  "Қант диабеті кезінде ластанған ауаға сезімталдық жоғары болуы мүмкін, оның ішінде жүрекке байланысты. Даладағы белсенділікті азайтыңыз, жүрек қағуы, ентігу не әдеттен тыс шаршау болса, дәрігерге қаралыңыз және қандағы қантты дәрігер айтқандай бақылаңыз.")
_("advice.allergy_care",
  "With an allergic disease, polluted air may make symptoms worse. Check the air quality before going out, spend less time outside when it is high, and in a car keep the windows closed with the air recirculating.",
  "При аллергии загрязнённый воздух может усиливать симптомы. Проверяйте качество воздуха перед выходом, при высоком загрязнении меньше бывайте на улице, а в машине закрывайте окна и включайте рециркуляцию.",
  "Аллергия кезінде ластанған ауа белгілерді күшейтуі мүмкін. Шығар алдында ауа сапасын тексеріңіз, ластану жоғары болса, далада азырақ болыңыз, көлікте терезені жауып, ішкі ауа айналымын қосыңыз.")

# ---------------------------------------------------------------- wellbeing
_("wb.title", "Taking care of yourself", "Забота о себе", "Өзіңізге қамқорлық")
_("wb.note.worried", "You said you feel a bit worried. That is understandable. These steps are for you.",
  "Вы отметили, что немного переживаете. Это понятно. Эти шаги для вас.", "Сіз сәл уайымдайтыныңызды айттыңыз. Бұл түсінікті. Бұл қадамдар сізге арналған.")
_("wb.note.stressed", "You said you feel stressed or anxious. Please be kind to yourself. If this has lasted for several days, talking to a professional is a good next step.",
  "Вы отметили, что испытываете стресс или тревогу. Пожалуйста, будьте добры к себе. Если это длится уже несколько дней, хороший следующий шаг поговорить со специалистом.",
  "Сіз күйзеліс не мазасыздық сезінетініңізді айттыңыз. Өзіңізге мейірімді болыңыз. Егер бұл бірнеше күннен бері созылса, келесі жақсы қадам маманмен сөйлесу.")

_("wb.block.why", "Why you may feel this way", "Почему вы можете так себя чувствовать", "Неліктен бұлай сезінуіңіз мүмкін")
_("wb.why.1", "Bad air can cause stress: it limits your daily activities outdoors, can keep you away from friends and family and disrupts your routine.",
  "Плохой воздух может вызывать стресс: он ограничивает ваши ежедневные занятия на улице, может отдалять от друзей и семьи и нарушает привычный распорядок.",
  "Нашар ауа күйзеліс тудыруы мүмкін: ол күнделікті далалық әрекеттерді шектейді, достар мен отбасынан алшақтатуы және әдеттегі тәртіпті бұзуы мүмкін.")
_("wb.why.2", "Long periods indoors can lead to loneliness and disturb sleep. For people with high blood pressure or heart disease, isolation can also affect physical health.",
  "Долгое пребывание дома может приводить к одиночеству и нарушать сон. У людей с высоким давлением или болезнями сердца изоляция может сказываться и на физическом здоровье.",
  "Үйде ұзақ болу жалғыздыққа әкеліп, ұйқыны бұзуы мүмкін. Қан қысымы жоғары немесе жүрек ауруы бар адамдарда оқшаулану дене денсаулығына да әсер етуі мүмкін.")
_("wb.why.3", "This is a normal reaction. Be patient with yourself and with the people around you: people may not cope the way they usually do.",
  "Это нормальная реакция. Будьте терпеливы к себе и к близким: люди могут справляться не так, как обычно.",
  "Бұл қалыпты реакция. Өзіңізге және айналаңыздағыларға шыдамды болыңыз: адамдар әдеттегідей төзе алмауы мүмкін.")

_("wb.block.signs", "Common signs of stress", "Частые признаки стресса", "Күйзелістің жиі белгілері")
_("wb.sign.1", "Worry, frustration, anger or sadness", "Тревога, раздражение, злость или грусть", "Уайым, ашу, ыза немесе мұң")
_("wb.sign.2", "Loss of appetite", "Потеря аппетита", "Тәбеттің жоғалуы")
_("wb.sign.3", "Tiredness or loss of energy", "Усталость или упадок сил", "Шаршау немесе қуаттың төмендеуі")
_("wb.sign.4", "Trouble concentrating or making decisions", "Трудно сосредоточиться или принимать решения", "Зейін қою немесе шешім қабылдау қиындығы")
_("wb.sign.5", "Nightmares and trouble sleeping", "Кошмары и проблемы со сном", "Қорқынышты түстер және ұйқының бұзылуы")
_("wb.sign.6", "Headaches, upset stomach or skin rashes", "Головные боли, расстройство желудка или сыпь на коже", "Бас ауруы, асқазанның бұзылуы немесе теріге бөртпе шығуы")
_("wb.sign.7", "Worsening of chronic health problems", "Ухудшение хронических заболеваний", "Созылмалы аурулардың нашарлауы")
_("wb.sign.8", "More use of alcohol, tobacco or other substances", "Больше алкоголя, табака или других веществ", "Алкоголь, темекі немесе басқа заттарды көбірек пайдалану")

_("wb.block.plan", "Plan ahead with the forecast", "Планируйте день по прогнозу", "Күнді болжам бойынша жоспарлаңыз")
_("wb.plan.1", "Check the forecast every day to decide when you can be active outdoors. Air quality can change quickly, so a cleaner time may come.",
  "Смотрите прогноз каждый день, чтобы решить, когда можно быть активным на улице. Качество воздуха может быстро меняться, так что чистое время может наступить.",
  "Болжамды күн сайын қарап, қашан далада белсенді бола алатыныңызды шешіңіз. Ауа сапасы тез өзгеруі мүмкін, сондықтан таза уақыт келуі ықтимал.")
_("wb.plan.2", "Plan outdoor errands and walks for the cleaner daytime hours, and keep the rest of the day for things you can do indoors.",
  "Дела и прогулки на улице планируйте на более чистые дневные часы, а остальное время занимайтесь тем, что можно делать дома.",
  "Далада істерді мен серуенді ауасы тазарақ күндізгі сағаттарға жоспарлаңыз, ал қалған уақытта үйде істейтін шаруалармен айналысыңыз.")
_("wb.plan.3", "Arrange a call or a meeting with someone you like, at home or in a place with clean indoor air such as a library or a shopping centre.",
  "Договоритесь о звонке или встрече с приятным вам человеком, дома или в месте с чистым воздухом в помещении, например в библиотеке или торговом центре.",
  "Өзіңізге жағымды адаммен үйде немесе кітапхана, сауда орталығы сияқты ауасы таза жабық жерде қоңырау шалуға немесе кездесуге келісіңіз.")
_("wb.plan.4", "Prepare in advance: the medicines you take, food and water at home, and a simple plan for the family for a bad-air day.",
  "Подготовьтесь заранее: лекарства, которые вы принимаете, еда и вода дома и простой план для семьи на день с плохим воздухом.",
  "Алдын ала дайындалыңыз: қабылдайтын дәрілер, үйдегі азық-түлік пен су және ауасы нашар күнге арналған отбасылық қарапайым жоспар.")

_("wb.block.body", "Take care of your body", "Позаботьтесь о теле", "Денеңізге қамқорлық жасаңыз")
_("wb.body.1", "Eat regular healthy meals, drink enough water and try to get enough sleep. Lack of sleep makes it harder to cope.",
  "Питайтесь регулярно и полезно, пейте достаточно воды и старайтесь высыпаться. Недосып затрудняет справляться со стрессом.",
  "Үнемі және пайдалы тамақтаныңыз, суды жеткілікті ішіп, жеткілікті ұйықтауға тырысыңыз. Ұйқы жетіспесе, күйзеліске төтеп беру қиындайды.")
_("wb.body.2", "Keep moving indoors: use the stairs in a building with filtered air, dance, join a group class, or exercise at home if your indoor air is cleaner than outside.",
  "Двигайтесь в помещении: поднимайтесь по лестнице в здании с очищенным воздухом, танцуйте, ходите на групповые занятия или занимайтесь дома, если воздух в помещении чище, чем на улице.",
  "Үй ішінде қозғалыңыз: ауасы тазартылған ғимараттағы баспалдақпен көтеріліңіз, билеңіз, топтық сабақтарға қатысыңыз немесе бөлме ауасы сыртқыдан таза болса, үйде жаттығыңыз.")

_("wb.block.connect", "Stay connected", "Оставайтесь на связи", "Байланыста болыңыз")
_("wb.connect.1", "Keep in touch with friends and family and share how you feel. A call, a message or a meal together at home all help.",
  "Поддерживайте связь с друзьями и семьёй и делитесь тем, что чувствуете. Помогают звонок, сообщение или совместная еда дома.",
  "Достарыңызбен және отбасыңызбен байланыста болып, сезімдеріңізбен бөлісіңіз. Қоңырау, хабарлама немесе үйде бірге тамақтану көмектеседі.")
_("wb.connect.2", "People need different amounts of time with others. Many days together at home can bring irritability, so keep a balance between time with others and time for yourself.",
  "Людям нужно разное количество времени с другими. Много дней вместе дома может приводить к раздражению, поэтому держите баланс между общением и временем для себя.",
  "Адамдарға өзгелермен бірге болу үшін әртүрлі уақыт қажет. Үйде бірнеше күн бірге болу ашуланшақтыққа әкелуі мүмкін, сондықтан қарым-қатынас пен жеке уақыт арасындағы тепе-теңдікті сақтаңыз.")
_("wb.connect.older", "If you are an older adult, ask a neighbour or a relative to check in on you now and then: long periods indoors can cut contact with others and disrupt your routine.",
  "Если вы пожилой человек, попросите соседа или родственника иногда вас навещать или звонить: долгое пребывание дома может сократить общение и нарушить распорядок.",
  "Егер сіз егде жастағы адам болсаңыз, көрші не туысыңыздан анда-санда хабарласып тұруын сұраңыз: үйде ұзақ болу қарым-қатынасты азайтып, күн тәртібін бұзуы мүмкін.")

_("wb.block.calm", "Calm your mind", "Успокойте ум", "Көңіліңізді тыныштандырыңыз")
_("wb.calm.1", "Slow breathing: breathe in slowly and deeply, then breathe out slowly. Repeat 10 times. Do it indoors or in a place with good ventilation.",
  "Медленное дыхание: медленно и глубоко вдохните, затем медленно выдохните. Повторите 10 раз. Делайте это дома или в месте с хорошей вентиляцией.",
  "Баяу тыныс алу: баяу әрі терең дем алып, баяу дем шығарыңыз. 10 рет қайталаңыз. Мұны үйде немесе желдетілуі жақсы жерде жасаңыз.")
_("wb.calm.2", "Gently notice your thoughts, feelings and body sensations without judging them. This can help you understand why you feel anxious and what you can do.",
  "Спокойно замечайте свои мысли, чувства и ощущения в теле, не осуждая их. Это поможет понять, почему вы тревожитесь и что можно сделать.",
  "Ойларыңызды, сезімдеріңізді және дене сезімдерін айыптамай, байыппен бақылаңыз. Бұл неліктен мазасызданатыныңызды және не істей алатыныңызды түсінуге көмектеседі.")
_("wb.calm.3", "Bad-air days pass. Use the forecast to see when the air gets better.",
  "Дни с плохим воздухом проходят. По прогнозу видно, когда воздух станет лучше.", "Ауасы нашар күндер өтіп кетеді. Болжам бойынша ауаның қашан жақсаратынын көруге болады.")
_("wb.calm.4", "Take breaks and make time for things you enjoy.", "Делайте перерывы и находите время для того, что вам приятно.", "Үзіліс жасап, өзіңізге ұнайтын істерге уақыт табыңыз.")

_("wb.block.children", "If you look after children", "Если вы заботитесь о детях", "Егер сіз балаларға қамқорлық жасасаңыз")
_("wb.children.1", "Children pick up on how adults react. Stay calm and look after your own feelings too.",
  "Дети считывают реакцию взрослых. Сохраняйте спокойствие и заботьтесь о своих чувствах тоже.", "Балалар ересектердің реакциясын байқайды. Сабыр сақтап, өз сезімдеріңізге де қамқорлық жасаңыз.")
_("wb.children.2", "Keep children's daily routine and activities as normal as possible, indoors when the air is bad.",
  "Сохраняйте у детей привычный распорядок и занятия, по возможности как обычно, а в плохой воздух дома.",
  "Балалардың күн тәртібі мен әрекеттерін мүмкіндігінше әдеттегідей сақтаңыз, ауа нашар болса үй ішінде.")
_("wb.children.3", "Answer their questions openly and honestly in simple words suited to their age, and watch how much news and social media about the air they see.",
  "Отвечайте на вопросы открыто и честно простыми словами по возрасту ребёнка и следите, сколько новостей и соцсетей о воздухе он видит.",
  "Сұрақтарына ашық және шыншыл, жасына сай қарапайым сөздермен жауап беріңіз және ауа туралы жаңалықтар мен әлеуметтік желіні қаншалықты көретінін қадағалаңыз.")
_("wb.children.4", "Use the forecast to plan outdoor time when the air is better, and help children meet friends in places with cleaner indoor air.",
  "Планируйте прогулки на время, когда воздух лучше, и помогайте детям встречаться с друзьями в местах с более чистым воздухом в помещении.",
  "Ауа жақсырақ уақытқа далада болуды жоспарлап, балалардың достарымен ауасы тазарақ жабық орындарда кездесуіне көмектесіңіз.")

_("wb.block.help", "When to ask for help", "Когда просить о помощи", "Қашан көмек сұрау керек")
_("wb.help.1", "If worry, sadness, tiredness or sleep problems get in the way of your daily life for several days, contact a health professional.",
  "Если тревога, грусть, усталость или проблемы со сном мешают повседневной жизни несколько дней, обратитесь к специалисту по здоровью.",
  "Егер уайым, мұң, шаршау немесе ұйқы мәселелері бірнеше күн бойы күнделікті өмірге кедергі келтірсе, денсаулық саласының маманына хабарласыңыз.")
_("wb.help.2", "You can also talk about your feelings with a counsellor, a psychologist or someone you trust.",
  "Вы также можете поговорить о своих чувствах с консультантом, психологом или человеком, которому доверяете.",
  "Сезімдеріңіз туралы кеңесшімен, психологпен немесе сенімді адаммен де сөйлесе аласыз.")
_("wb.help.3", "If you or someone close to you is in immediate danger, call the emergency number 112.",
  "Если вам или близкому человеку грозит непосредственная опасность, звоните по номеру 112.", "Егер сізге немесе жақын адамыңызға тікелей қауіп төнсе, 112 нөміріне қоңырау шалыңыз.")
_("wb.help.young", "If you are under 18, tell a parent, a teacher or another adult you trust how you feel.",
  "Если вам нет 18 лет, расскажите родителям, учителю или другому взрослому, которому доверяете, как вы себя чувствуете.",
  "Егер сізге 18 жас толмаса, өз күйіңіз туралы ата-анаңызға, мұғалімге немесе сенімді басқа ересек адамға айтыңыз.")


# ---------------------------------------------------------------- website interface (new home page)
_('ui.site.title', 'TYNYS — Understand your air', 'TYNYS — Дышите осознанно', 'TYNYS — Ауаны танып, еркін тыныстаңыз')
_('ui.site.skip', 'Skip to content', 'Перейти к содержимому', 'Негізгі мазмұнға өту')
_('ui.site.nav.about', 'About', 'О проекте', 'Жоба туралы')
_('ui.site.nav.how', 'How it works', 'Как работает', 'Қалай жұмыс істейді')
_('ui.site.nav.why', 'Why it matters', 'Почему важно', 'Неге маңызды')
_('ui.site.nav.science', 'Our technology', 'ML-модель', 'ML моделі')
_('ui.site.nav.faq', 'FAQ', 'Вопросы', 'Сұрақтар')
_('ui.site.nav.demo', 'Explore the map', 'Открыть карту', 'Картаны ашу')
_('ui.site.hero.eyebrow', 'AIR INTELLIGENCE · ALMATY', 'ВОЗДУХ ГОРОДА · АЛМАТЫ', 'ҚАЛА АУАСЫ · АЛМАТЫ')
_('ui.site.hero.title1', 'Understand the air.', 'Понимайте воздух.', 'Ауаны түсініңіз.')
_('ui.site.hero.title2', 'Breathe with confidence.', 'Дышите свободнее.', 'Еркінірек тыныстаңыз.')
_('ui.site.hero.desc', 'Explore air quality in Almaty, see a 24-hour PM2.5 forecast and receive practical guidance adapted to your profile.', 'Узнавайте о качестве воздуха в Алматы, смотрите прогноз PM₂.₅ на 24 часа и получайте рекомендации с учётом ваших индивидуальных особенностей.', 'Алматы ауасының сапасын зерттеңіз, PM₂.₅ көрсеткішінің 24 сағаттық болжамын көріңіз және жеке ерекшеліктеріңізге сай ұсыныстар алыңыз.')
_('ui.site.hero.cta', 'Explore the map', 'Исследовать карту', 'Картаны зерттеу')
_('ui.site.hero.secondary', 'How it works', 'Как это работает', 'Қалай жұмыс істейді')
_('ui.site.hero.fact1', 'Forecast horizon', 'Горизонт прогноза', 'Болжам мерзімі')
_('ui.site.hero.fact2', 'Key indicator', 'Главный показатель', 'Негізгі көрсеткіш')
_('ui.site.hero.fact3', 'Interface languages', 'Языка интерфейса', 'Интерфейс тілі')
_('ui.site.hero.float1', 'Better decisions', 'Лучше планируйте день', 'Күнді дұрыс жоспарлау')
_('ui.site.hero.float2', 'Forecast & insight', 'Прогноз и объяснение', 'Болжам және түсіндірме')
_('ui.site.sources.label', 'DATA & TECHNOLOGY', 'Данные и технологии', 'ДЕРЕКТЕР МЕН ТЕХНОЛОГИЯ')
_('ui.site.about.kicker', 'MEET TYNYS', 'ЗНАКОМЬТЕСЬ С TYNYS', 'TYNYS ЖОБАСЫМЕН ТАНЫСЫҢЫЗ')
_('ui.site.about.title', 'Air-quality data made understandable.', 'Когда данные о воздухе становятся понятными.', 'Ауа сапасы туралы түсінікті деректер.')
_('ui.site.about.desc', 'TYNYS turns pollution measurements and a machine-learning forecast into information that helps plan the day. Built with Almaty residents in mind.', 'TYNYS превращает измерения загрязнения воздуха и прогноз машинного обучения в информацию, которую можно использовать при планировании дня. Проект создан для жителей Алматы.', 'TYNYS ауа ластануының өлшемдері мен машиналық оқыту болжамын күнді жоспарлауға көмектесетін ақпаратқа айналдырады. Жоба Алматы тұрғындары үшін жасалған.')
_('ui.site.about.link', 'Try TYNYS', 'Попробовать TYNYS', 'TYNYS қолданып көру')
_('ui.site.about.card1.title', 'City map', 'Карта города', 'Қала картасы')
_('ui.site.about.card1.desc', 'Monitoring stations, address search and location selection around Almaty.', 'Станции мониторинга, поиск адреса и выбор точки на карте Алматы.', 'Бақылау станциялары, мекенжай іздеу және Алматы картасынан орынды таңдау.')
_('ui.site.about.card2.title', '24-hour outlook', 'Прогноз на сутки', '24 сағаттық болжам')
_('ui.site.about.card2.desc', 'An XGBoost model estimates PM2.5 concentration 24 hours ahead.', 'Модель XGBoost оценивает концентрацию PM₂.₅ через 24 часа.', 'XGBoost моделі PM₂.₅ концентрациясын 24 сағат алға болжайды.')
_('ui.site.about.card3.title', 'Your own profile', 'С учётом особенностей', 'Жеке ерекшеліктерге сай')
_('ui.site.about.card3.desc', 'An informational risk score can reflect your age and selected conditions.', 'Информационная оценка риска зависит от возраста и выбранного профиля.', 'Ақпараттық қауіп көрсеткіші жасыңыз бен таңдаған жағдайларыңызға байланысты есептеледі.')
_('ui.site.about.card4.title', 'Transparent results', 'Прозрачный результат', 'Ашық әрі түсінікті нәтиже')
_('ui.site.about.card4.desc', 'SHAP explains model factors, and the data mode is always clearly labeled.', 'SHAP показывает факторы прогноза, а режим данных обозначается явно.', 'SHAP болжам факторларын түсіндіреді, ал дерек режимі әрқашан анық көрсетіледі.')
_('ui.site.how.kicker', 'SIMPLE BY DESIGN', 'ПРОСТО И ПОЛЕЗНО', 'ҚАРАПАЙЫМ ЖӘНЕ ПАЙДАЛЫ')
_('ui.site.how.title', 'Four steps to a more informed day.', 'Четыре шага к более осознанному дню.', 'Күніңізді саналы жоспарлаудың төрт қадамы.')
_('ui.site.how.desc', 'From a chosen place to practical guidance — in one application.', 'От выбора места до практических рекомендаций — в одном сервисе.', 'Орын таңдаудан пайдалы кеңестерге дейін — барлығы бір сервисте.')
_('ui.site.how.s1.title', 'Choose a location', 'Выберите место', 'Орынды таңдаңыз')
_('ui.site.how.s1.desc', 'Search for an address or choose a point on the map.', 'Найдите адрес или укажите точку на карте.', 'Мекенжай іздеңіз немесе картадан нүкте таңдаңыз.')
_('ui.site.how.s2.title', 'Add your profile', 'Добавьте профиль', 'Профильді толтырыңыз')
_('ui.site.how.s2.desc', 'Enter your age and any relevant selected conditions.', 'Укажите возраст и важные для вас условия.', 'Жасыңызды және өзіңізге қатысты жағдайларды белгілеңіз.')
_('ui.site.how.s3.title', 'See the forecast', 'Посмотрите прогноз', 'Болжамды көріңіз')
_('ui.site.how.s3.desc', 'View the PM2.5 outlook and a model explanation.', 'Получите прогноз PM₂.₅ и пояснение модели.', 'PM₂.₅ болжамын және модель түсіндірмесін қараңыз.')
_('ui.site.how.s4.title', 'Get guidance', 'Получите советы', 'Ұсыныстар алыңыз')
_('ui.site.how.s4.desc', 'Review informational recommendations for your profile.', 'Посмотрите информационные рекомендации по профилю.', 'Профиліңізге арналған ақпараттық ұсыныстармен танысыңыз.')
_('ui.site.why.kicker', 'WHY IT MATTERS', 'ПОЧЕМУ ЭТО ВАЖНО', 'БҰЛ НЕГЕ МАҢЫЗДЫ')
_('ui.site.why.title', 'Air quality shapes everyday choices.', 'Качество воздуха влияет на обычные решения.', 'Ауа сапасы күнделікті шешімдерге әсер етеді.')
_('ui.site.why.desc', 'Air quality varies by place and time. People with different sensitivities may respond differently to the same pollution level.', 'Качество воздуха меняется в зависимости от места и времени. Люди с разной чувствительностью могут по-разному реагировать на одно и то же загрязнение.', 'Ауа сапасы орын мен уақытқа байланысты өзгереді. Әртүрлі сезімталдығы бар адамдар бірдей ластану деңгейіне әрқалай әсерленуі мүмкін.')
_('ui.site.why.p1', 'Plan walks and outdoor activities with more context.', 'Удобнее планировать прогулки и активность на улице.', 'Серуен мен сырттағы белсенділікті дұрыс жоспарлауға көмектеседі.')
_('ui.site.why.p2', 'Recognize when extra caution might be helpful.', 'Проще понять, когда стоит быть осторожнее.', 'Қашан сақ болу керегін түсінуге көмектеседі.')
_('ui.site.why.p3', 'Understand where the measurements and forecasts come from.', 'Видно, откуда взялись данные и прогноз.', 'Өлшемдер мен болжамның қайдан алынғанын көресіз.')
_('ui.site.demo.kicker', 'TRY IT YOURSELF', 'ПОПРОБУЙТЕ САМИ', 'ӨЗІҢІЗ БАЙҚАП КӨРІҢІЗ')
_('ui.site.demo.title', 'Your city. Your air. Your choice.', 'Ваш город. Ваш воздух. Ваш выбор.', 'Сіздің қалаңыз. Сіздің ауаңыз. Сіздің таңдауыңыз.')
_('ui.site.demo.desc', 'Select a location, choose your profile and explore the forecast and guidance.', 'Выберите точку на карте, настройте профиль и посмотрите прогноз с рекомендациями.', 'Картадан орын таңдап, профиліңізді баптап, болжам мен ұсыныстарды қараңыз.')
_('ui.site.demo.checking', 'Checking data source…', 'Проверяем источник данных…', 'Дереккөз тексеріліп жатыр…')
_('ui.site.demo.fullscreen', 'Open full app', 'Развернуть приложение', 'Қосымшаны толық ашу')
_('ui.site.demo.note', 'Archive / Demo mode shows historical data. Live is enabled only when recent, usable OpenAQ observations are available.', 'Режим Archive / Demo показывает исторические данные. Live включается только при доступных и актуальных измерениях OpenAQ.', 'Archive / Demo режимінде тарихи деректер көрсетіледі. Live тек өзекті әрі жарамды OpenAQ өлшемдері бар кезде қосылады.')
_('ui.site.science.kicker', 'BEHIND THE TECHNOLOGY', 'ВНУТРИ ТЕХНОЛОГИИ', 'ТЕХНОЛОГИЯ ҚАЛАЙ ЖҰМЫС ІСТЕЙДІ')
_('ui.site.science.title', 'More than numbers. An explainable forecast.', 'Не просто цифры. Объяснимый прогноз.', 'Жай ғана сандар емес. Түсіндірілетін болжам.')
_('ui.site.science.desc', 'Measurements, weather data and machine learning work together. Personal guidance is calculated separately using transparent rules.', 'Система объединяет измерения станций, метеоданные, машинное обучение и отдельные прозрачные правила для рекомендаций.', 'Жүйе станция өлшемдерін, ауа райы деректерін, машиналық оқытуды және ұсыныстарға арналған ашық ережелерді біріктіреді.')
_('ui.site.science.c1', 'PM2.5 observations and weather variables provide model inputs.', 'Измерения PM₂.₅ и погодные параметры используются как входные данные.', 'PM₂.₅ өлшемдері мен ауа райы көрсеткіштері модельге кіріс деректер ретінде беріледі.')
_('ui.site.science.c2', 'The model estimates PM2.5 concentration 24 hours ahead.', 'Модель оценивает концентрацию PM₂.₅ на 24 часа вперёд.', 'Модель PM₂.₅ концентрациясын 24 сағат алға болжайды.')
_('ui.site.science.c3', 'SHAP explains model contributions; distinct rules produce personal risk guidance.', 'Объяснение прогноза и отдельные правила для личного показателя риска.', 'SHAP модель болжамын түсіндіреді, ал жеке қауіп көрсеткіші бөлек ережелермен есептеледі.')
_('ui.site.science.eval', 'Historical holdout · XGBoost', 'Историческая тестовая выборка · XGBoost', 'Тарихи тест жиыны · XGBoost')
_('ui.site.science.caveat', 'MAE comes from historical evaluation, not validated Live forecasts. TYNYS does not provide medical diagnoses.', 'MAE измерена на исторических данных, это не подтверждённая точность Live-прогнозов. TYNYS не ставит медицинских диагнозов.', 'MAE тарихи деректер бойынша есептелді, бұл Live болжамының расталған дәлдігі емес. TYNYS медициналық диагноз қоймайды.')
_('ui.site.faq.kicker', 'GOOD TO KNOW', 'ХОРОШО ЗНАТЬ', 'БІЛГЕН ЖӨН')
_('ui.site.faq.title', 'Frequently asked questions', 'Частые вопросы', 'Жиі қойылатын сұрақтар')
_('ui.site.faq.desc', 'Transparency is part of TYNYS. We clearly label data sources and the limits of our findings.', 'Прозрачность — часть TYNYS. Мы отдельно показываем источник данных и ограничения результатов.', 'Ашықтық — TYNYS қағидаларының бірі. Дереккөздер мен нәтижелердің шектеулері анық көрсетіледі.')
_('ui.site.faq.q1', 'Is this a medical diagnosis?', 'Это медицинский диагноз?', 'Бұл медициналық диагноз ба?')
_('ui.site.faq.a1', 'No. The personal risk score is an informational rule-based estimate and does not replace a medical consultation.', 'Нет. Персональный показатель риска основан на информационных правилах и не заменяет консультацию врача.', 'Жоқ. Жеке қауіп көрсеткіші ақпараттық ережелерге негізделген және дәрігер кеңесін алмастырмайды.')
_('ui.site.faq.q2', 'Why do I sometimes see Archive / Demo?', 'Почему иногда отображается Archive / Demo?', 'Неге кейде Archive / Demo көрсетіледі?')
_('ui.site.faq.a2', 'If current sensor data are unavailable or fail freshness checks, the app clearly switches to a historical demonstration.', 'Если актуальные показания станций недоступны или не проходят проверки качества, система честно использует историческую демонстрацию.', 'Егер станциялардың өзекті өлшемдері жоқ немесе сапа тексерісінен өтпесе, жүйе тарихи демонстрацияға ауысқанын анық көрсетеді.')
_('ui.site.faq.q3', 'Are the forecast and personal risk the same thing?', 'Прогноз и персональный риск — это одно и то же?', 'Болжам мен жеке қауіп көрсеткіші бір нәрсе ме?')
_('ui.site.faq.a3', 'No. XGBoost predicts PM2.5. Personal risk scores and advice use a separate set of transparent profile-based rules.', 'Нет. XGBoost прогнозирует PM₂.₅. Личный показатель риска и рекомендации рассчитываются отдельно по правилам с учётом профиля.', 'Жоқ. XGBoost PM₂.₅ деңгейін болжайды. Жеке қауіп көрсеткіші мен ұсыныстар профильге негізделген бөлек ережелермен есептеледі.')
_('ui.site.faq.q4', 'Where is the source code?', 'Где посмотреть исходный код?', 'Бастапқы кодты қайдан көруге болады?')
_('ui.site.faq.a4', 'Source code, methodology and limitations are documented in the project repository.', 'Код, описание методов и ограничения находятся в репозитории проекта.', 'Бастапқы код, әдістеме және шектеулер жоба репозиторийінде сипатталған.')
_('ui.site.footer.desc', 'Understand Almaty air. A research-based ML project.', 'Умный взгляд на воздух Алматы. Исследовательский ML-проект.', 'Алматы ауасына саналы көзқарас. Машиналық оқытуға негізделген зерттеу жобасы.')
_('ui.site.footer.note', 'Information service, not medical advice.', 'Информационный сервис, не медицинская консультация.', 'Ақпараттық сервис, медициналық кеңес емес.')

# ---------------------------------------------------------------- helpers
def _idx(lang: str) -> int:
    return LANGS.index(lang if lang in LANGS else DEFAULT_LANG)


def t(key: str, lang: str, **kw) -> str:
    text = S[key][_idx(lang)]
    return text.format(**kw) if kw else text


def ui_strings(lang: str) -> dict:
    """Strings the web page needs (interface, level names, category names)."""
    i = _idx(lang)
    return {k: v[i] for k, v in S.items() if k.startswith(("ui.", "level.", "cat."))}
