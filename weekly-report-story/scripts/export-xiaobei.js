(() => {
  'use strict';

  const origin = 'https://report.ke.com';
  const reportApi = '/api/v2/report/';
  const pageSize = 20;
  const dateFormatter = new Intl.DateTimeFormat('sv-SE', { timeZone: 'Asia/Shanghai' });

  function isWeekly(report) {
    return report.tempId === 3 && report.periodType === 2 && report.state === 1;
  }

  function normalize(report) {
    if (!isWeekly(report) || !Array.isArray(report.columns)) {
      throw new Error('响应缺少已提交周报的正文字段');
    }
    return {
      id: report.idStr,
      from: dateFormatter.format(report.reportDateStart),
      to: dateFormatter.format(report.reportDateEnd),
      submittedAt: new Date(report.ctime).toISOString(),
      source: origin + '/p/report/' + encodeURIComponent(report.idStr),
      sections: report.columns
        .filter(column => typeof column.text === 'string' && column.text.trim())
        .map(column => ({ title: column.columnName, text: column.text })),
      cooperation: report.cooperationSummary || '',
      attachmentCount: Array.isArray(report.attachments) ? report.attachments.length : 0,
    };
  }

  function toMarkdown(reports) {
    const lines = ['# 小贝历史周报', ''];
    for (const report of reports) {
      lines.push('## ' + report.from + ' 至 ' + report.to, '');
      lines.push('[查看原始汇报](' + report.source + ')', '');
      for (const section of report.sections) {
        lines.push('### ' + section.title, '', section.text, '');
      }
      if (typeof report.cooperation === 'string' && report.cooperation.trim()) {
        lines.push('### 需要的协同和帮助', '', report.cooperation, '');
      }
      if (report.attachmentCount) {
        lines.push('附件数量：' + report.attachmentCount + '（请在原汇报查看）', '');
      }
    }
    return lines.join('\n') + '\n';
  }

  function sortedUnique(details) {
    const byId = new Map(details.filter(isWeekly).map(report => [report.idStr, report]));
    return [...byId.values()].map(normalize).sort((a, b) => b.from.localeCompare(a.from));
  }

  async function getJson(path, request) {
    const response = await request(origin + path, {
      credentials: 'same-origin',
      redirect: 'error',
      headers: { Accept: 'application/json' },
    });
    if (!response.ok || !response.headers.get('content-type')?.includes('json')) {
      throw new Error('小贝返回了 HTTP ' + response.status + '，请确认浏览器登录仍然有效');
    }
    return response.json();
  }

  async function fetchHistory(request) {
    const reportIds = new Set();
    const cursors = new Set();
    let cursor;
    let expectedOwner;
    for (;;) {
      const params = new URLSearchParams({ pageSize: String(pageSize) });
      if (cursor !== undefined) {
        params.set('sinceId', cursor);
        params.set('page', cursor);
      }
      const rows = await getJson(reportApi + 'list/my?' + params, request);
      if (!Array.isArray(rows)) throw new Error('我的汇报列表格式发生变化');
      for (const row of rows.filter(isWeekly)) {
        if (typeof row.idStr !== 'string' || !row.reportUserCode) {
          throw new Error('周报列表缺少记录编号或汇报人');
        }
        expectedOwner ??= row.reportUserCode;
        if (row.reportUserCode !== expectedOwner) throw new Error('我的汇报列表包含多个汇报人');
        reportIds.add(row.idStr);
      }
      if (rows.length < pageSize) break;
      cursor = String(rows.at(-1).id);
      if (!/^\d+$/.test(cursor) || cursors.has(cursor)) {
        throw new Error('分页游标异常，已停止导出');
      }
      cursors.add(cursor);
    }
    const details = [];
    for (const id of reportIds) {
      const report = await getJson(reportApi + encodeURIComponent(id), request);
      if (report.idStr !== id || report.reportUserCode !== expectedOwner || !isWeekly(report)) {
        throw new Error('详情与列表中的周报不一致，已停止导出');
      }
      details.push(report);
    }
    return sortedUnique(details);
  }

  if (typeof module === 'object' && module.exports) {
    module.exports = { fetchHistory, sortedUnique, toMarkdown };
    return;
  }
  if (location.origin !== origin) throw new Error('请在已登录的小贝汇报网页上运行');

  return fetchHistory(window.fetch.bind(window)).then(reports => {
    if (!reports.length) throw new Error('我的汇报没有已提交的周报');
    const file = new Blob([toMarkdown(reports)], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(file);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = '小贝历史周报-' + dateFormatter.format(new Date()) + '.md';
    anchor.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    console.info('已请求下载 ' + reports.length + ' 份小贝周报');
    return reports.length;
  }).catch(error => {
    console.error('小贝周报导出失败：' + error.message);
  });
})();
