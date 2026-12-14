/* 사료나라 사료원료 사이트 동작 스크립트 */
(function () {
  'use strict';

  // 모바일 메뉴
  var menuBtn = document.querySelector('.menu-btn');
  var nav = document.querySelector('.nav');
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // 사진이 아직 없으면 무늬 배경만 남김
  // (assets/img/<이름>.jpg 를 먼저 찾고, 없으면 .png, 둘 다 없으면 제거)
  document.querySelectorAll('.ph img').forEach(function (img) {
    function fail() {
      if (/\.jpg$/.test(img.src)) { img.src = img.src.replace(/\.jpg$/, '.png'); }
      else { img.remove(); }
    }
    img.addEventListener('error', fail);
    if (img.complete && img.naturalWidth === 0) fail();
  });

  // 원료 도감 필터
  var catalog = document.querySelector('[data-catalog]');
  if (catalog) {
    var cards = Array.prototype.slice.call(catalog.querySelectorAll('.card'));
    var chips = Array.prototype.slice.call(document.querySelectorAll('[data-group]'));
    var bulk = document.querySelector('[data-bulk]');
    var countEl = document.querySelector('[data-count]');
    var emptyEl = document.querySelector('.empty');
    var state = { group: '전체', bulk: false };

    var params = new URLSearchParams(location.search);
    if (params.get('group')) state.group = params.get('group');
    if (params.get('bulk') === '1') { state.bulk = true; if (bulk) bulk.checked = true; }

    function apply() {
      var n = 0;
      cards.forEach(function (c) {
        var show = (state.group === '전체' || c.dataset.group === state.group) && (!state.bulk || c.dataset.bulk === '1');
        c.hidden = !show;
        if (show) n++;
      });
      chips.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.group === state.group ? 'true' : 'false'); });
      if (countEl) countEl.textContent = n;
      if (emptyEl) emptyEl.style.display = n ? 'none' : 'block';
    }
    chips.forEach(function (b) {
      b.addEventListener('click', function () { state.group = b.dataset.group; apply(); });
    });
    if (bulk) bulk.addEventListener('change', function () { state.bulk = bulk.checked; apply(); });
    apply();
  }

  // 견적 요청 폼
  var form = document.querySelector('[data-quote-form]');
  if (form) {
    var cfg = window.SITE || {};
    var pre = new URLSearchParams(location.search).get('item');
    if (pre) {
      var sel = form.querySelector('[name=item]');
      Array.prototype.forEach.call(sel.options, function (o) { if (o.value === pre) sel.value = pre; });
    }
    var msg = form.querySelector('.form-msg');

    function check(name, ok) {
      var f = form.querySelector('[name=' + name + ']').closest('.field');
      f.classList.toggle('invalid', !ok);
      return ok;
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var d = {
        item: form.item.value,
        qty: form.qty.value.trim(),
        region: form.region.value.trim(),
        phone: form.phone.value.trim(),
        memo: form.memo ? form.memo.value.trim() : '',
        agree: form.agree.checked
      };
      var phoneOk = /^0\d{1,2}-?\d{3,4}-?\d{4}$/.test(d.phone.replace(/\s/g, ''));
      var ok = [check('qty', !!d.qty), check('region', !!d.region), check('phone', phoneOk)].every(Boolean);
      if (!d.agree) { ok = false; }
      msg.style.display = d.agree ? 'none' : 'block';
      msg.textContent = d.agree ? '' : '개인정보 수집·이용에 동의해 주세요.';
      if (!ok) return;

      var id = 'Q-' + Date.now().toString().slice(-6);
      var next = form.getAttribute('action') + '?' + new URLSearchParams({
        id: id, item: d.item, qty: d.qty, region: d.region,
        phone: d.phone.replace(/(\d{3})-?(\d{3,4})-?(\d{4})/, '$1-****-$3')
      }).toString();
      // 메모는 주소창에 남기지 않고 완료 화면에서만 잠깐 보여 준다
      try { sessionStorage.setItem('quoteMemo', d.memo); } catch (err) {}

      // 접수 주소가 설정되어 있으면 실제로 전송 (data/site.json 의 quoteEndpoint)
      if (cfg.quoteEndpoint) {
        var btn = form.querySelector('button[type=submit]');
        btn.disabled = true; btn.textContent = '보내는 중…';
        fetch(cfg.quoteEndpoint, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
          // 받는 이메일에서 읽기 쉽도록 항목 이름을 한글로 보낸다. _로 시작하는 값은 FormSubmit 설정.
          body: JSON.stringify({
            _subject: '[견적 요청] ' + d.item + ' · ' + d.region + ' (' + id + ')',
            _template: 'table',
            '접수번호': id, '원료': d.item, '수량': d.qty, '농장 지역': d.region,
            '연락처': d.phone, '메모': d.memo || '(없음)', '보낸 페이지': location.href
          })
        }).then(function (r) {
          if (!r.ok) throw new Error(r.status);
          return r.json().catch(function () { return {}; });
        }).then(function (res) {
          // FormSubmit은 실패해도 200으로 답하고 success 값으로 알려 준다
          if (String(res.success) === 'false') throw new Error(res.message);
          location.href = next;
        }).catch(function (err) {
          if (window.console) console.warn('견적 전송 실패:', err && err.message);
          btn.disabled = false; btn.textContent = '견적 요청 보내기';
          msg.style.display = 'block';
          msg.textContent = '전송에 실패했습니다. 전화로 문의해 주세요.';
        });
      } else {
        location.href = next;
      }
    });
  }

  // 견적 완료 화면에 접수 내용 표시
  var done = document.querySelector('[data-done]');
  if (done) {
    var p = new URLSearchParams(location.search);
    ['id', 'item', 'qty', 'region', 'phone'].forEach(function (k) {
      var el = done.querySelector('[data-f=' + k + ']');
      if (el && p.get(k)) el.textContent = p.get(k);
    });
    var memo = '';
    try { memo = sessionStorage.getItem('quoteMemo') || ''; sessionStorage.removeItem('quoteMemo'); } catch (err) {}
    if (memo) {
      done.querySelector('[data-f=memo]').textContent = memo;
      Array.prototype.forEach.call(done.querySelectorAll('[data-memo-row]'), function (el) { el.hidden = false; });
    }
  }
})();
