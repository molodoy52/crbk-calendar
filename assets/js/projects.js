/* =========================================================
   ДАННЫЕ КАЛЕНДАРЯ ПРОЕКТОВ
   Правки из макета вносятся здесь — вёрстку трогать не нужно.

   Шкала: месяцы с MONTHS_FROM (включительно) по MONTHS_TO.
   bar: [начало, конец] — позиция полосы в месяцах от начала шкалы
        (0 = начало первого месяца, 1.5 = середина второго и т.д.)
   items: вехи внутри полосы, по порядку слева направо
        icon: start | deadline | award | date
   ========================================================= */

window.CAL_FROM = { year: 2025, month: 9 };   // сентябрь 2025
window.CAL_TO   = { year: 2027, month: 1 };   // январь 2027 (включительно)

window.PROJECTS = [
  {
    name: 'МИКС Россия', url: 'https://mixxrussia.ru/',
    bars: [{ from: 7.45, to: 15.1, items: [
      { icon: 'start',    title: 'Старт приёма работ',    date: '18 мая' },
      { icon: 'deadline', title: 'Дедлайн приёма работ',  date: '25 сентября' },
      { icon: 'award',    title: 'Церемония награждения', date: 'Ноябрь' },
    ]}]
  },
  {
    name: 'Фестиваль Перспектум', url: 'https://perspectum.ru/',
    bars: [{ from: 4.5, to: 15.1, items: [
      { icon: 'start',    title: 'Старт приёма работ',     date: '16 февраля' },
      { icon: 'deadline', title: 'Дедлайн приёма работ',   date: '18 сентября' },
      { icon: 'award',    title: 'Объявление победителей', date: 'Ноябрь' },
    ]}]
  },
  {
    name: 'Red Apple', url: 'https://festival.ru/',
    bars: [{ from: 7.45, to: 15.1, items: [
      { icon: 'start',    title: 'Старт приёма работ',    date: '12 мая' },
      { icon: 'deadline', title: 'Дедлайн приёма работ',  date: 'Август' },
      { icon: 'award',    title: 'Церемония награждения', date: '12 ноября' },
    ]}]
  },
  {
    name: '1Й Региональный фестиваль рекламы', url: 'https://1festival.ru/',
    bars: [{ from: 6.4, to: 14.1, items: [
      { icon: 'start',    title: 'Старт приёма работ',    date: '6 апреля' },
      { icon: 'deadline', title: 'Дедлайн приёма работ',  date: '7 августа' },
      { icon: 'award',    title: 'Церемония награждения', date: '18 сентября' },
    ]}]
  },
  {
    name: '«НПБК. Эффективность»', url: 'https://grandawards.ru/',
    bars: [
      { from: 1.45, to: 10.2, items: [
        { icon: 'start',    title: 'Старт приёма работ',    date: '17 ноября' },
        { icon: 'deadline', title: 'Дедлайн приёма работ',  date: '27 марта' },
        { icon: 'award',    title: 'Церемония награждения', date: 'Июнь' },
      ]},
      { from: 13.45, to: 15.35, items: [
        { icon: 'start', title: 'Старт X сезона', date: 'Ноябрь' },
      ]},
    ]
  },
  {
    name: 'ADCR Awards', url: 'adcr.html', page: true,
    bars: [{ from: 6.4, to: 14.1, items: [
      { icon: 'start',    title: 'Старт приёма работ',    date: '20 апреля' },
      { icon: 'deadline', title: 'Дедлайн приёма работ',  date: '21 августа' },
      { icon: 'award',    title: 'Церемония награждения', date: '8 октября' },
    ]}]
  },
  {
    name: 'НРФ Регионы', url: '#',
    bars: [{ from: 12.5, to: 14.2, items: [
      { icon: 'date', title: 'Даты', date: '18 сентября' },
    ]}]
  },
  {
    name: 'НРФ\'10 и Неделя Рекламы', url: 'https://advertisingforum.ru/',
    bars: [{ from: 13.5, to: 15.1, items: [
      { icon: 'date', title: 'Даты', date: 'Ноябрь' },
    ]}]
  },
];
