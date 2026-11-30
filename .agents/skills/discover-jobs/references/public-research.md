# Public research for Job Scout

Search by role and location, then verify the official listing. Rotate accurate
aliases such as AI engineer, computer vision engineer, Python backend engineer,
full-stack developer, research engineer, and funded PhD. Try translated titles
when useful, such as ingénieur de recherche or ingénieur vision par ordinateur.
Use generic region terms such as Europe when none are supplied.

| Source key | Public pages to search |
| --- | --- |
| `lever` | Employer postings on `jobs.lever.co` and `jobs.eu.lever.co`. The official posting page can expose `JobPosting.datePosted`. |
| `workable` | [Workable-hosted jobs](https://apply.workable.com/) on `apply.workable.com`. |
| `smartrecruiters` | Employer postings on `jobs.smartrecruiters.com`. The app can also poll configured employer boards. |
| `euraxess` | [EURAXESS jobs and funding](https://euraxess.ec.europa.eu/jobs/search). |
| `inria` | [Inria job listings](https://jobs.inria.fr/public/classic/en/offres). |
| `fraunhofer` | [Fraunhofer careers](https://jobs.fraunhofer.de/). |
| `academictransfer` | [AcademicTransfer jobs](https://www.academictransfer.com/en/jobs/). |
| `ashby` | Employer postings on `jobs.ashbyhq.com`. |
| `wttj` | Employer postings on `www.welcometothejungle.com`. Open the individual job and check its publication date. |
| `staufenbiel` | [Staufenbiel jobs](https://staufenbiel.de/jobs) for graduates and early-career professionals. |
| `jobmesh` | [JobMESH](https://jobmesh.de/) for German industry jobs. Check the individual listing and follow the original advert when available. |
| `make-it-in-germany` | [Make it in Germany job listings](https://www.make-it-in-germany.com/en/working-in-germany/job-listings). Check the listing's `Online since` / `Online seit` date or verify the date on the original Federal Employment Agency advert. |
| `englishjobs` | [EnglishJobs Europe](https://englishjobs.eu/) and all the country boards listed below. |
| `research-in-germany` | [Research in Germany job directory](https://www.research-in-germany.org/your-goal/research-position/find-a-job.html). Use for discovery and coverage. Follow its links and import individual vacancies under their actual supported sources. |
| `phdgermany` | [DAAD PhDGermany](https://www.daad.de/en/studying-in-germany/phd-studies-research/phd-germany/). Keep the `phd-id` parameter on the detail link. |
| `france-travail` | [France Travail job search](https://candidat.francetravail.fr/offres/recherche). |
| `apec` | [Apec job search](https://www.apec.fr/candidat/recherche-emploi.html) for French professional and technical roles. |
| `cnrs` | [CNRS employment portal](https://emploi.cnrs.fr/) for research staff, postdocs and doctoral contracts. Match any board or feed publication date to the exact vacancy reference. |
| `abg` | [Association Bernard Gregory vacancies](https://emploi.abg.asso.fr/fr/candidatOffres) for research jobs and PhD offers. |

### EnglishJobs country coverage

Use the [network's country directory](https://englishjobs.eu/) and these boards
on a full run. Search by title on the country sites themselves, including
Switzerland. Use the Europe-wide and remote search for additional discovery.

| Countries | Boards |
| --- | --- |
| Austria, Belgium, Switzerland | [Austria](https://englishjobsearch.at/), [Belgium](https://englishjobs.be/), [Switzerland](https://englishjobsearch.ch/) |
| Czechia, Germany, Denmark | [Czechia](https://englishjobs.cz/), [Germany](https://englishjobs.de/), [Denmark](https://englishjobs.dk/) |
| Spain, Finland, France | [Spain](https://englishjobs.es/), [Finland](https://englishjobs.fi/), [France](https://englishjobs.fr/) |
| Hungary, Italy, Luxembourg | [Hungary](https://englishjobs.hu/), [Italy](https://englishjobs.it/), [Luxembourg](https://englishjobs.lu/) |
| Netherlands, Norway, Poland | [Netherlands](https://englishjobsearch.nl/), [Norway](https://englishjobs.no/), [Poland](https://englishjobs.pl/) |
| Portugal, Romania, Sweden | [Portugal](https://englishjobs.pt/), [Romania](https://englishjobs.ro/), [Sweden](https://englishjobsearch.se/) |

Import public `/job/` pages that the network hosts itself under `englishjobs`.
When a search result links out, open the employer's advert and use its actual
supported source key. Skip redirect URLs and postings whose open status or
publication date cannot be verified. Mark `englishjobs` as `partial` if some
country boards could not be checked, and name the gaps in the run summary.

### Searching and verifying postings

Check each site during a full run where tools allow. Search indexing and page
access vary. Use an institution's original posting when you can verify it and
it belongs to one of the supported sites. Avoid adding the same role from an
aggregator and its official mirror. Save factual metadata and a short
paraphrase only. Leave unstated sponsorship, funding, dates, and requirements
unknown.

Use several targeted searches across role families and regions. For deeper
coverage, use the public board's own filters or check an employer's official
careers page for links to individual postings. If a relevant employer uses
Greenhouse, Lever, or SmartRecruiters, its verified public board identifier can
also extend the private API watchlist. Keep real watchlists outside Git.

Write a private JSON bundle with the structure below. `checked_at` is the
actual recent check time in ISO format with a timezone. In `coverage`, use
`ok` for a search you completed, `partial` for incomplete verification, and
`error` when a source could not be checked. Omit a source you did not attempt.
Every posting's source must appear in coverage. An `error` source has no
postings. Set `open` only after checking the original job page and any stated
deadline. Use ISO dates for optional `deadline` and `published_at`. The
optional `location`, `workplace`, and `role_type` fields must be public facts.
For `research` mode, include `published_at` and `publication_evidence` for each
posting. The evidence field names the date field or label on the official
posting or public feed. For example, use `Official posting JobPosting.datePosted`
when it appears on the job page. A creation timestamp or search-engine crawl
date does not establish when the employer published the posting.

```json
{
  "version": 1,
  "checked_at": "2026-01-01T12:00:00+00:00",
  "coverage": {"inria": "ok", "workable": "partial"},
  "postings": [
    {
      "source": "inria",
      "url": "https://jobs.inria.fr/public/classic/en/offres/2026-00001",
      "title": "Fictional Research Engineer",
      "employer": "Fictional example",
      "open": true,
      "published_at": "2026-01-01",
      "publication_evidence": "Official posting publication date label",
      "summary": "Requirements: Experience with Python and automated testing. Responsibilities: Maintain research data pipelines."
    }
  ]
}
```

That example is fictional. For a selected web-only job, use a separate fresh
bundle (usually one posting) checked after the ranking report was generated.
Call `select-job` with `--research-verification` and the bundle's private
absolute path.
