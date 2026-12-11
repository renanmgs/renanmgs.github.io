// Design Notes: navbar, mobile menu and the list's filters (project and topic, kept in the URL).
document.addEventListener('DOMContentLoaded', () => {
  const navbar = document.querySelector('.navbar');
  const onScroll = () => navbar.classList.toggle('scrolled', window.scrollY > 50);
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  const toggle = document.querySelector('.nav-toggle');
  const links = document.querySelector('.nav-links');
  if (toggle && links) {
    const close = () => {
      toggle.classList.remove('active');
      links.classList.remove('active');
      document.body.style.overflow = '';
    };
    toggle.addEventListener('click', () => {
      toggle.classList.toggle('active');
      links.classList.toggle('active');
      document.body.style.overflow = links.classList.contains('active') ? 'hidden' : '';
    });
    links.querySelectorAll('a').forEach(a => a.addEventListener('click', close));
    document.addEventListener('click', e => {
      if (!toggle.contains(e.target) && !links.contains(e.target)) close();
    });
  }

  const grid = document.getElementById('postGrid');
  if (!grid) return;

  const cards = [...grid.querySelectorAll('.post-card')];
  const empty = document.getElementById('blogEmpty');
  const params = new URLSearchParams(location.search);
  const state = { project: params.get('project') || 'all', topic: params.get('topic') || 'all' };

  function apply() {
    let shown = 0;
    cards.forEach(card => {
      const okProject = state.project === 'all' || card.dataset.project === state.project;
      const okTopic = state.topic === 'all' || card.dataset.topics.split(' ').includes(state.topic);
      card.hidden = !(okProject && okTopic);
      if (!card.hidden) shown++;
    });
    empty.hidden = shown > 0;
    document.querySelectorAll('[data-filter-project]').forEach(b =>
      b.classList.toggle('active', b.dataset.filterProject === state.project));
    document.querySelectorAll('[data-filter-topic]').forEach(b =>
      b.classList.toggle('active', b.dataset.filterTopic === state.topic));
    const q = new URLSearchParams();
    if (state.project !== 'all') q.set('project', state.project);
    if (state.topic !== 'all') q.set('topic', state.topic);
    history.replaceState(null, '', q.toString() ? `?${q}` : location.pathname);
  }

  document.querySelectorAll('[data-filter-project]').forEach(b =>
    b.addEventListener('click', () => { state.project = b.dataset.filterProject; apply(); }));
  document.querySelectorAll('[data-filter-topic]').forEach(b =>
    b.addEventListener('click', () => { state.topic = b.dataset.filterTopic; apply(); }));

  apply();
});
