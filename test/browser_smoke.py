"""Deterministic browser smoke tests; all environmental responses mocked."""
import json
from urllib.parse import urlparse, parse_qs
import subprocess
import time
from urllib.request import urlopen
from playwright.sync_api import sync_playwright, expect

BASE = "http://127.0.0.1:8080"
server = subprocess.Popen(["node", "server.mjs"])
try:
    for _ in range(50):
        try:
            with urlopen(BASE, timeout=1):
                break
        except OSError:
            time.sleep(.1)
    else:
        raise RuntimeError("Local server unavailable")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 390, "height": 844})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        weather = {"timezone":"UTC","current":{"time":"2027-01-01T00:00","temperature_2m":30,"relative_humidity_2m":60,"apparent_temperature":32},"daily":{"time":["2027-01-01"],"temperature_2m_max":[31],"temperature_2m_min":[20]},"hourly":{"time":["2027-01-01T01:00"],"temperature_2m":[30],"relative_humidity_2m":[60]}}
        air = {"timezone":"UTC","current":{"time":"2027-01-01T00:00","us_aqi":50,"pm2_5":10,"pm10":20}}
        def reply(route, payload):
            route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin":"*"}, body=json.dumps(payload))
        page.route("https://geocoding-api.open-meteo.com/**", lambda route: reply(route, {"results":[{"name":"Example","country":"Test country","latitude":1,"longitude":2}]}))
        page.route("https://api.open-meteo.com/**", lambda route: reply(route, weather))
        page.route("https://air-quality-api.open-meteo.com/**", lambda route: reply(route, air))
        map_requests = []
        page.route("https://www.openstreetmap.org/**", lambda route: (map_requests.append(route.request.url), route.fulfill(status=200, content_type="text/html", body="<p>Mock map</p>")))
        def archive_reply(route):
            args = parse_qs(urlparse(route.request.url).query)
            reply(route, {"timezone":"UTC","daily":{"time":[args["start_date"][0]],"temperature_2m_mean":[20],"temperature_2m_min":[15],"temperature_2m_max":[25],"precipitation_sum":[0]}})
        page.route("https://archive-api.open-meteo.com/**", archive_reply)
        page.route("**/api/v1/locations?*", lambda route: reply(route, {"mode":"synthetic","locations":[{"id":"synthetic-example","label":"Synthetic example"}]}))
        page.route("**/api/v1/observations/latest?*", lambda route: reply(route, {"mode":"synthetic","observations":[{"source":"fixture","model_time":"2027-01-01T00:00Z","retrieved_at":"2027-01-01T00:00Z","payload":{"values":{"temperature_2m":30},"units":{"temperature_2m":"°C"}}}]}))
        nasa_requests=[]
        def nasa_reply(route):
            nasa_requests.append(route.request.url)
            q=parse_qs(urlparse(route.request.url).query)
            from datetime import datetime,timedelta
            d=datetime.strptime(q["start"][0],"%Y%m%d")
            a,b=q["start"][0],(d+timedelta(days=1)).strftime("%Y%m%d")
            reply(route,{"header":{"fill_value":-999},"parameters":{"T2M":{"units":"C"},"RH2M":{"units":"%"},"PRECTOTCORR":{"units":"mm/day"}},"properties":{"parameter":{"T2M":{a:20,b:22},"RH2M":{a:50,b:55},"PRECTOTCORR":{a:0,b:1}}}})
        page.route("https://power.larc.nasa.gov/**",nasa_reply)
        page.emulate_media(reduced_motion="reduce")
        geo_requests=[]
        def geo_reply(route):
            geo_requests.append(route.request.url)
            path=urlparse(route.request.url).path
            if path.endswith("/scenes"):
                reply(route,{"schema":"chi.scene-catalog.v1","items":[{"id":"fixture-scene","datetime":"2026-12-01T00:00:00Z","platform":"sentinel-2c","cloudCover":0}]})
            elif path.endswith("/country-search"):
                reply(route,{"schema":"chi.country-search.v1","countries":[{"iso3":"KEN","name":"Kenya"}]})
            else:
                reply(route,{"schema":"chi.country-population.v1","iso3":"KEN","year":2025,"population":123456,"areaKm2":1000,"density":123.456})
        page.route("**/api/v1/geo/**",geo_reply)
        model_requests=[]
        def model_reply(route):
            q=parse_qs(urlparse(route.request.url).query)
            model=q["models"][0]
            model_requests.append(model)
            from datetime import datetime,timezone
            start=int(datetime.fromisoformat(q["start_hour"][0]).replace(tzinfo=timezone.utc).timestamp())
            if model=="ecmwf_ifs025":
                route.fulfill(status=503,body="unavailable")
                return
            value=20 if model=="gfs_global" else 22
            reply(route,{"utc_offset_seconds":0,"hourly_units":{"temperature_2m":"°C"},"hourly":{"time":[start+i*3600 for i in range(24)],"temperature_2m":[value]*24}})
        page.route("https://api.open-meteo.com/v1/forecast?*models=*",model_reply)
        page.goto(BASE)
        page.locator("#stored-mode").select_option("synthetic")
        page.locator("#stored-load").click()
        page.locator("#stored-sites button").first.click()
        expect(page.locator("#stored-values")).to_contain_text("SIMULATED")
        expect(page.locator("#stored-values")).to_contain_text("30°C")
        expect(page.locator("#dashboard")).to_be_hidden()
        expect(page.locator("#institution-demo")).to_be_hidden()
        page.locator("#institution-open").click()
        expect(page.locator("#institution-preview-results tbody tr")).to_have_count(4)
        expect(page.locator("#institution-preview-results")).to_contain_text("Not permitted in proposed design")
        page.locator("#institution-role").select_option("admin")
        expect(page.locator("#institution-preview-results .permitted")).to_have_count(3)
        page.locator("#institution-topic").select_option("heat")
        expect(page.locator("#institution-preview-results tbody tr")).to_have_count(2)
        page.locator("#institution-org").select_option("coast")
        expect(page.locator("#institution-preview-results")).to_contain_text("No fictional drafts match")
        page.locator("#institution-topic").select_option("all")
        expect(page.locator("#institution-preview-results tbody tr")).to_have_count(2)
        expect(page.locator("#institution-preview-results")).not_to_contain_text("DEMO-001")
        page.locator("#language").click()
        expect(page.locator("#institution-title")).to_have_text("معاينة لوحة المؤسسات")
        expect(page.locator("#institution-preview-results")).to_contain_text("مراجعة بشرية مطلوبة")
        page.locator("#language").click()
        page.locator("#institution-open").click()
        expect(page.locator("#institution-demo")).to_be_hidden()
        page.locator("#decision-build").click()
        expect(page.locator("#decision-status")).to_contain_text("Human review required")
        expect(page.locator("#decision-results")).to_contain_text("Planning only")
        expect(page.locator("#decision-results")).to_contain_text("Value unavailable")
        expect(page.locator("#decision-results article")).to_have_count(4)
        with page.expect_download() as dl:
            page.locator("#decision-export").click()
        with open(dl.value.path(),encoding="utf-8") as fp:
            decision=json.load(fp)
            assert decision["schema"]=="chi.decision-draft.v1"
            assert decision["context"]["mode"]=="planning-only"
            assert decision["context"]["location"] is None
            assert decision["reviewStatus"]=="human-review-required"
        page.locator("#decision-topic").select_option("air")
        expect(page.locator("#decision-export")).to_be_disabled()
        page.locator("#decision-build").click()
        expect(page.locator("#decision-results article")).to_have_count(2)
        page.locator("#language").click()
        expect(page.locator("#decision-title")).to_have_text("مساحة دعم القرارات")
        expect(page.locator("#decision-status")).to_contain_text("مراجعة بشرية مطلوبة")
        page.locator("#language").click()
        page.locator("#copilot-load").click()
        expect(page.locator("#copilot-form")).to_be_visible()
        page.locator("#copilot-query").fill("heat index")
        page.locator("#copilot-form button[type=submit]").click()
        expect(page.locator("#copilot-status")).to_contain_text("Related references only")
        expect(page.locator("#copilot-results article").first).to_contain_text("Heat forecast tools")
        page.locator("#copilot-results article").first.locator("button").click()
        expect(page.locator("#copilot-status")).to_contain_text("Stored reference summary")
        expect(page.locator("#copilot-results a")).to_have_attribute("href","https://www.weather.gov/safety/heat-index")
        page.locator("#copilot-mode").select_option("local-observation")
        expect(page.locator("#copilot-export")).to_be_disabled()
        expect(page.locator("#copilot-query-field")).to_be_hidden()
        page.locator("#copilot-form button[type=submit]").click()
        expect(page.locator("#copilot-status")).to_contain_text("No answer generated")
        expect(page.locator("#copilot-results")).to_contain_text("Verified environmental observations")
        with page.expect_download() as dl:
            page.locator("#copilot-export").click()
        with open(dl.value.path(),encoding="utf-8") as fp:
            packet=json.load(fp)
            assert packet["schema"]=="chi.browser-research-scope.v1"
            assert packet["status"]=="abstained" and packet["answerGenerated"] is False
            assert "query" not in packet and not packet["sources"]
        page.locator("#language").click()
        expect(page.locator("#copilot-title")).to_have_text("المساعد البحثي · مساحة المراجع")
        expect(page.locator("#copilot-results")).to_contain_text("رصد بيئي موثق")
        page.locator("#language").click()
        page.locator("#copilot-clear").click()
        expect(page.locator("#copilot-export")).to_be_disabled()
        page.locator("#evidence-load").click()
        expect(page.locator("#evidence-results article")).to_have_count(11)
        page.locator("#evidence-query").fill("heat index")
        page.locator("#evidence-search").click()
        expect(page.locator("#evidence-results article").first).to_contain_text("Heat forecast tools")
        page.locator("#evidence-query").fill("جودة الهواء")
        page.locator("#evidence-topic").select_option("air")
        expect(page.locator("#evidence-results article")).to_have_count(1)
        expect(page.locator("#evidence-results a")).to_have_attribute("href","https://www.who.int/en/news-room/fact-sheets/detail/ambient-%28outdoor%29-air-quality-and-health")
        page.locator("#brief-build").click()
        expect(page.locator("#brief-status")).to_contain_text("Human review required")
        expect(page.locator("#brief-results article")).to_have_count(1)
        expect(page.locator("#brief-results")).to_contain_text("who-air")
        with page.expect_download() as dl:
            page.locator("#brief-export").click()
        with open(dl.value.path(),encoding="utf-8") as fp:
            packet=json.load(fp)
            assert packet["schema"]=="chi.research-brief.v1"
            assert packet["sources"][0]["id"]=="who-air" and "query" not in packet
            assert packet["reviewStatus"]=="human-review-required"
        page.locator("#language").click()
        expect(page.locator("#evidence-title")).to_have_text("مكتبة الأدلة العلمية")
        expect(page.locator("#evidence-results")).to_contain_text("تلوث الهواء الخارجي والصحة")
        expect(page.locator("#brief-status")).to_contain_text("مراجعة بشرية مطلوبة")
        page.locator("#language").click()
        page.locator("#evidence-query").fill("zzzxqnonexistent")
        page.locator("#evidence-search").click()
        expect(page.locator("#evidence-results")).to_contain_text("No matching reference")
        expect(page.locator("#brief-export")).to_be_disabled()
        page.locator("#brief-build").click()
        expect(page.locator("#brief-status")).to_contain_text("No supporting reference matched")
        expect(page.locator("#brief-export")).to_be_disabled()
        page.locator("#climate-demo").click()
        expect(page.locator("#climate-mode")).to_contain_text("SYNTHETIC")
        expect(page.locator("#climate-year")).to_have_value("2025")
        expect(page.locator("#climate-metrics")).to_contain_text("12/12")
        page.locator("#climate-year").select_option("2023")
        expect(page.locator("#climate-metrics")).to_contain_text("11/12")
        expect(page.locator("#climate-chart .climate-missing")).to_have_count(1)
        page.locator("#language").click()
        expect(page.locator("#climate-title")).to_have_text("آلة الزمن المناخية")
        page.locator("#language").click()
        with page.expect_download() as dl:
            page.locator("#climate-export").click()
        with open(dl.value.path(),encoding="utf-8") as fp:
            climate=json.load(fp)
            assert climate["schema"]=="chi.climate-history.v1" and climate["mode"]=="synthetic"
            assert climate["annual"][2]["anomalyC"] is None
        page.locator("#climate-file").set_input_files({"name":"invalid-climate.json","mimeType":"application/json","buffer":b"{}"})
        expect(page.locator("#climate-status")).to_have_text("Invalid climate input.")
        expect(page.locator("#climate-export")).to_be_disabled()
        page.locator("#climate-clear").click()
        expect(page.locator("#climate-content")).to_be_hidden()
        page.locator("#multi-demo").click()
        expect(page.locator("#multi-mode")).to_contain_text("SYNTHETIC")
        expect(page.locator("#multi-year")).to_have_value("2025")
        expect(page.locator("#multi-coverage")).to_contain_text("12/12")
        expect(page.locator("#multi-results table").first.locator("tbody tr")).to_have_count(3)
        page.locator("#multi-year").select_option("2023")
        expect(page.locator("#multi-coverage")).to_contain_text("11/12")
        expect(page.locator("#multi-results table").first.locator("tbody")).not_to_contain_text("°C")
        july=page.locator("#multi-results table").nth(1).locator("tbody tr").filter(has_text="2023-07")
        expect(july).to_contain_text("No")
        expect(july).not_to_contain_text("°C")
        page.locator("#language").click()
        expect(page.locator("#multi-title")).to_have_text("المقارنة المناخية بين المناطق")
        page.locator("#language").click()
        with page.expect_download() as dl:
            page.locator("#multi-export").click()
        with open(dl.value.path(),encoding="utf-8") as fp:
            comparison=json.load(fp)
            assert comparison["schema"]=="chi.multi-site-climate.v1"
            assert comparison["annual"][2]["commonMonths"]==11
            assert all(v["anomalyC"] is None for v in comparison["annual"][2]["values"])
        page.locator("#multi-files").set_input_files({"name":"invalid.json","mimeType":"application/json","buffer":b"{}"})
        expect(page.locator("#multi-status")).to_have_text("Invalid or incompatible climate inputs.")
        expect(page.locator("#multi-export")).to_be_disabled()
        page.locator("#multi-clear").click()
        expect(page.locator("#multi-content")).to_be_hidden()
        page.locator("#trend-demo").click()
        expect(page.locator("#trend-mode")).to_contain_text("SYNTHETIC")
        expect(page.locator("#trend-metrics")).to_contain_text("35/35")
        expect(page.locator("#trend-table tbody tr")).to_have_count(35)
        expect(page.locator("#trend-chart .uplot")).to_have_count(1)
        if page.locator("#unit").inner_text()=="°C":
            page.locator("#unit").click()
        expect(page.locator("#trend-table")).to_contain_text("°C")
        page.locator("#unit").click()
        expect(page.locator("#trend-table")).to_contain_text("°F")
        page.locator("#unit").click()
        page.locator("#language").click()
        expect(page.locator("#trend-title")).to_have_text("تحليل الاتجاه المناخي")
        page.locator("#language").click()
        with page.expect_download() as trend_dl:
            page.locator("#trend-export").click()
        with open(trend_dl.value.path(),encoding="utf-8") as fp:
            trend=json.load(fp)
        assert trend["schema"]=="chi.climate-trend.v1" and trend["mode"]=="synthetic"
        assert trend["completeYears"]==35 and trend["fit"]["slopeCPerDecade"]>0
        incomplete=page.evaluate("async()=>{const m=await import('/climate-trend-view.js');const d=m.syntheticTrendInput();d.rows[0].value=null;return d;}")
        page.locator("#trend-file").set_input_files({"name":"incomplete.json","mimeType":"application/json","buffer":json.dumps(incomplete).encode()})
        expect(page.locator("#trend-reasons")).to_contain_text("fit withheld")
        expect(page.locator("#trend-metrics")).to_contain_text("34/35")
        with page.expect_download() as missing_dl:
            page.locator("#trend-export").click()
        with open(missing_dl.value.path(),encoding="utf-8") as fp:
            missing=json.load(fp)
        assert missing["fit"] is None and missing["annual"][0]["meanC"] is None
        page.locator("#trend-file").set_input_files({"name":"invalid.json","mimeType":"application/json","buffer":b"{}"})
        expect(page.locator("#trend-status")).to_have_text("Invalid trend input.")
        expect(page.locator("#trend-export")).to_be_disabled()
        page.locator("#trend-clear").click()
        expect(page.locator("#trend-content")).to_be_hidden()
        page.locator("#scenario-demo").click()
        expect(page.locator("#scenario-mode")).to_contain_text("SYNTHETIC")
        expect(page.locator("#scenario-summary tbody tr")).to_have_count(4)
        expect(page.locator("#scenario-temperature-chart .uplot")).to_have_count(1)
        expect(page.locator("#scenario-pm-chart .uplot")).to_have_count(1)
        page.locator("#scenario-selected").select_option("warmer")
        expect(page.locator("#scenario-monthly tbody tr")).to_have_count(12)
        page.locator("#scenario-temperatureDeltaC-1").fill("3")
        expect(page.locator("#scenario-export")).to_be_disabled()
        expect(page.locator("#scenario-results")).to_be_hidden()
        page.locator("#scenario-form button[type=submit]").click()
        expect(page.locator("#scenario-results")).to_be_visible()
        with page.expect_download() as scenario_dl:
            page.locator("#scenario-export").click()
        with open(scenario_dl.value.path(),encoding="utf-8") as fp:
            scenario=json.load(fp)
        assert scenario["schema"]=="chi.environmental-sensitivity.v1"
        assert scenario["cases"][1]["annual"]["temperature"]["mean"]==23
        assert scenario["cases"][1]["annual"]["pm25"]["mean"]==15
        page.locator("#scenario-add").click()
        page.locator("#scenario-add").click()
        expect(page.locator("#scenario-add")).to_be_disabled()
        expect(page.locator("#scenario-export")).to_be_disabled()
        page.locator("#scenario-cases fieldset").last.locator("button").click()
        expect(page.locator("#scenario-add")).to_be_enabled()
        page.locator("#scenario-form button[type=submit]").click()
        expect(page.locator("#scenario-summary tbody tr")).to_have_count(5)
        if page.locator("#unit").inner_text()=="°C":
            page.locator("#unit").click()
        page.locator("#unit").click()
        expect(page.locator("#scenario-summary")).to_contain_text("°F")
        expect(page.locator("#scenario-summary")).to_contain_text("µg/m³")
        page.locator("#unit").click()
        page.locator("#language").click()
        expect(page.locator("#scenario-title")).to_have_text("سيناريوهات الحساسية البيئية")
        page.locator("#language").click()
        missing_scenario=page.evaluate("async()=>{const m=await import('/environmental-scenario-view.js');const d=m.syntheticScenarioInput();d.rows[0].pm25=null;return d;}")
        page.locator("#scenario-file").set_input_files({"name":"missing.json","mimeType":"application/json","buffer":json.dumps(missing_scenario).encode()})
        expect(page.locator("#scenario-summary")).to_contain_text("11/12")
        expect(page.locator("#scenario-export")).to_be_enabled()
        page.locator("#scenario-file").set_input_files({"name":"invalid.json","mimeType":"application/json","buffer":b"{}"})
        expect(page.locator("#scenario-status")).to_have_text("Invalid input or out-of-bounds assumptions.")
        expect(page.locator("#scenario-export")).to_be_disabled()
        page.locator("#scenario-clear").click()
        expect(page.locator("#scenario-editor")).to_be_hidden()
        def gis_source(units,scene=False):
            return dict(dataset="fixture",version="1",license="synthetic",period="2026-01-01",units=units,**({"scene_id":"fixture-scene"} if scene else {}))
        lst=dict(schema="chi.landsat-lst.v1",mode="synthetic",units="degC",total_cells=6,valid_cells=1,valid_fraction=1/6,mean_c=29.5,mean_reported_uncertainty_k=1,max_uncertainty_k=3,provenance=dict(mode="synthetic",product="Landsat 8/9 Collection 2 Level 2",processing_level="L2SP",sources=dict(st_b10=gis_source("raw DN",True),qa_pixel=gis_source("bitmask",True),st_qa=gis_source("raw DN",True))))
        page.locator("#research-file").set_input_files({"name":"lst.json","mimeType":"application/json","buffer":json.dumps(lst).encode()})
        expect(page.locator("#research-meta")).to_contain_text("not air temperature")
        expect(page.locator("#research-values")).to_contain_text("1/6")
        expect(page.locator("#research-svg")).to_be_hidden()
        page.locator("#language").click()
        expect(page.locator("#research-meta")).to_contain_text("حرارة سطح الأرض")
        page.locator("#language").click()
        col=dict(schema="chi.grid-colocation.v1",mode="synthetic",units="degC",reference_year=2026,scene_date="2026-01-01",total_cells=4,known_population_cells=3,valid_surface_cells=3,common_cells=2,known_population=60,covered_population=40,uncovered_known_population=20,known_population_coverage=2/3,common_cell_mean_c=31,population_weighted_surface_mean_c=33,provenance=dict(mode="synthetic",sources=dict(population=dict(gis_source("people per cell"),period="2026",reference_year=2026),surface_temperature=gis_source("degC",True))),upstream_surface_provenance=lst["provenance"])
        page.locator("#research-file").set_input_files({"name":"colocation.json","mimeType":"application/json","buffer":json.dumps(col).encode()})
        expect(page.locator("#research-meta")).to_contain_text("Descriptive spatial overlap only")
        expect(page.locator("#research-values")).to_contain_text("66.667%")
        expect(page.locator("#research-svg")).to_be_hidden()
        page.locator("#language").click()
        expect(page.locator("#research-meta")).to_contain_text("التطابق المكاني للسكان وحرارة السطح")
        page.locator("#language").click()
        with page.expect_download() as dl:
            page.locator("#research-export").click()
        with open(dl.value.path(),encoding="utf-8") as fp:
            preview=json.load(fp)
            assert preview["data"]["kind"]=="grid-colocation" and preview["data"]["coveredPopulation"]==40
        col["known_population_coverage"]=1
        page.locator("#research-file").set_input_files({"name":"bad-colocation.json","mimeType":"application/json","buffer":json.dumps(col).encode()})
        expect(page.locator("#research-status")).to_contain_text("Invalid or unsupported")
        expect(page.locator("#research-export")).to_be_disabled()
        pop=dict(schema="chi.population-aggregation.v1",mode="synthetic",factor=2,input_cells=8,missing_input_cells=1,output_cells=2,complete_output_cells=1,known_input_population=30,output_population=22,known_population_in_incomplete_blocks=8,provenance=dict(mode="synthetic",sources=dict(population=gis_source("people per cell"))))
        page.locator("#research-file").set_input_files({"name":"population.json","mimeType":"application/json","buffer":json.dumps(pop).encode()})
        expect(page.locator("#research-meta")).to_contain_text("Missing cells are not zero")
        expect(page.locator("#research-values")).to_contain_text("1/2")
        with page.expect_download() as dl:
            page.locator("#research-export").click()
        with open(dl.value.path(),encoding="utf-8") as fp:
            preview=json.load(fp)
            assert preview["data"]["kind"]=="population-aggregation" and preview["data"]["excludedKnownPopulation"]==8
        pop["output_population"]=31
        page.locator("#research-file").set_input_files({"name":"bad-pop.json","mimeType":"application/json","buffer":json.dumps(pop).encode()})
        expect(page.locator("#research-export")).to_be_disabled()
        expect(page.locator("#research-status")).to_contain_text("Invalid or unsupported")
        backtest=json.loads("{\"schema\":\"chi.backtest-result.v1\",\"mode\":\"synthetic\",\"variable\":\"temperature_2m\",\"units\":\"C\",\"site\":{\"id\":\"fixture\",\"spatial_support\":\"synthetic point\"},\"reference\":{\"type\":\"synthetic\",\"source\":\"fixture\",\"version\":\"1\"},\"models\":[{\"id\":\"A\",\"source\":\"fixture\",\"version\":\"1\"}],\"lead_hours\":24,\"start\":\"2026-01-02T00:00:00Z\",\"end\":\"2026-01-03T00:00:00Z\",\"as_of\":\"2026-01-04T00:00:00Z\",\"reference_count\":2,\"common_count\":1,\"baseline_count\":0,\"persistence\":{\"pairs\":0,\"missing_pairs\":0,\"mae\":null,\"rmse\":null,\"bias\":null},\"results\":[{\"model\":\"A\",\"coverage\":0.5,\"individual\":{\"pairs\":1,\"missing_pairs\":1,\"mae\":1,\"rmse\":1,\"bias\":-1},\"common\":{\"pairs\":1,\"missing_pairs\":0,\"mae\":1,\"rmse\":1,\"bias\":-1},\"baseline_matched\":{\"pairs\":0,\"missing_pairs\":0,\"mae\":null,\"rmse\":null,\"bias\":null}}]}")
        page.locator("#research-file").set_input_files({"name":"backtest.json","mimeType":"application/json","buffer":json.dumps(backtest).encode()})
        expect(page.locator("#research-meta")).to_contain_text("All-model matched cohort")
        expect(page.locator("#research-meta")).to_contain_text("50%")
        expect(page.locator("#research-meta")).to_contain_text("Persistence baseline")
        calibration=json.loads("{\"schema\":\"chi.calibration-result.v1\",\"mode\":\"synthetic\",\"variable\":\"temperature_2m\",\"units\":\"C\",\"site\":{\"id\":\"fixture\",\"spatial_support\":\"synthetic point\"},\"reference\":{\"type\":\"synthetic\",\"source\":\"fixture\",\"version\":\"1\"},\"models\":[{\"id\":\"A\",\"source\":\"fixture\",\"version\":\"1\"},{\"id\":\"B\",\"source\":\"fixture\",\"version\":\"1\"}],\"lead_hours\":3,\"start\":\"2026-01-01T00:00:00Z\",\"end\":\"2026-01-04T08:00:00Z\",\"as_of\":\"2026-01-04T09:00:00Z\",\"training_freeze\":\"2026-01-02T16:00:00Z\",\"training_reference_count\":40,\"test_reference_count\":37,\"common_test_count\":37,\"results\":[{\"model\":\"A\",\"training_pairs\":40,\"test_coverage\":1,\"coefficients\":{\"mean_bias\":2,\"slope\":1,\"intercept\":-2},\"raw\":{\"pairs\":37,\"missing_pairs\":0,\"mae\":2,\"rmse\":2,\"bias\":2},\"bias_corrected\":{\"pairs\":37,\"missing_pairs\":0,\"mae\":0,\"rmse\":0,\"bias\":0},\"linear\":{\"pairs\":37,\"missing_pairs\":0,\"mae\":0,\"rmse\":0,\"bias\":0},\"bias_out_of_domain\":0,\"linear_out_of_domain\":0},{\"model\":\"B\",\"training_pairs\":40,\"test_coverage\":1,\"coefficients\":{\"mean_bias\":1,\"slope\":null,\"intercept\":null},\"raw\":{\"pairs\":37,\"missing_pairs\":0,\"mae\":3,\"rmse\":4,\"bias\":1},\"bias_corrected\":{\"pairs\":37,\"missing_pairs\":0,\"mae\":2,\"rmse\":3,\"bias\":0},\"linear\":null,\"bias_out_of_domain\":0,\"linear_out_of_domain\":null}]}")
        page.locator("#research-file").set_input_files({"name":"calibration.json","mimeType":"application/json","buffer":json.dumps(calibration).encode()})
        expect(page.locator("#research-meta")).to_contain_text("Frozen statistical correction")
        expect(page.locator("#research-meta")).to_contain_text("Mean bias correction")
        expect(page.locator("#research-meta")).to_contain_text("Linear fit unavailable")
        expect(page.locator("#research-values")).to_contain_text("37")
        page.locator("#language").click()
        expect(page.locator("#research-meta")).to_contain_text("التصحيح الإحصائي بتدريب ثابت")
        page.locator("#language").click()
        with page.expect_download() as dl:
            page.locator("#research-export").click()
        with open(dl.value.path(), encoding="utf-8") as fp:
            exported=json.load(fp)
            assert exported["data"]["kind"]=="calibration" and exported["data"]["results"][0]["biasCorrected"]["mae"]==0
        thermal={"schema":"chi.thermal-research.v1","mode":"synthetic","source":"fixture","units":"C","method_version":"test","utci":0,"wbgt":None}
        page.locator("#research-file").set_input_files({"name":"thermal.json","mimeType":"application/json","buffer":json.dumps(thermal).encode()})
        expect(page.locator("#research-mode")).to_contain_text("SYNTHETIC")
        expect(page.locator("#research-values")).to_contain_text("0 °C")
        expect(page.locator("#research-values")).to_contain_text("—")
        raster={"type":"FeatureCollection","features":[{"type":"Feature","geometry":{"type":"Polygon","coordinates":[[[30,20],[30.01,20],[30.01,19.99],[30,19.99],[30,20]]]},"properties":{"row":0,"col":0,"ndvi":0}}],"chi":{"schema":"chi.ndvi-layer.v1","mode":"synthetic","source_crs":"EPSG:4326","source_transform":[.01,0,30,0,-.01,20],"grid_width":2,"grid_height":2,"valid_cells":1,"total_cells":4,"provenance":{"mode":"synthetic","sources":{k:{"dataset":"fixture","version":"1","license":"test","period":"2026-01-01","units":"reflectance"} for k in ("red","nir")}}}}
        page.locator("#research-file").set_input_files({"name":"ndvi.geojson","mimeType":"application/geo+json","buffer":json.dumps(raster).encode()})
        expect(page.locator("#research-svg polygon")).to_have_count(1)
        expect(page.locator("#research-svg")).to_have_attribute("viewBox","0 0 2 2")
        expect(page.locator("#research-values")).to_contain_text("1/4")
        with page.expect_download() as dl:
            page.locator("#research-export").click()
        with open(dl.value.path(), encoding="utf-8") as fp:
            exported=json.load(fp)
            assert exported["data"]["mode"]=="synthetic" and "ring" not in exported["data"]["cells"][0]
        page.locator("#language").click()
        expect(page.locator("#research-title")).to_have_text("مساحة البحث العلمي")
        page.locator("#language").click()
        page.locator("#research-file").set_input_files({"name":"bad.json","mimeType":"application/json","buffer":b"{}"})
        expect(page.locator("#research-status")).to_contain_text("Invalid")
        expect(page.locator("#research-export")).to_be_disabled()
        page.locator("#research-clear").click()
        page.locator("#demo").click()
        expect(page.locator("#mode")).to_contain_text("SIMULATED")
        expect(page.locator("#decision-export")).to_be_disabled()
        page.locator("#decision-topic").select_option("heat")
        page.locator("#decision-build").click()
        expect(page.locator("#decision-results")).to_contain_text("Synthetic example")
        expect(page.locator("#decision-results")).to_contain_text("30 C")
        with page.expect_download() as dl:
            page.locator("#decision-export").click()
        with open(dl.value.path(),encoding="utf-8") as fp:
            decision=json.load(fp)
            assert decision["context"]["mode"]=="synthetic"
            assert decision["context"]["location"] is None

        expect(page.locator("#hourly-weather tbody tr")).to_have_count(24)
        expect(page.locator("#weather-chart canvas")).to_have_count(1)
        expect(page.locator("#daily-chart canvas")).to_have_count(1)
        expect(page.locator("#nasa-load")).to_be_disabled()
        expect(page.locator("#scene-load")).to_be_disabled()
        expect(page.locator("#global-status")).to_have_text("Local map ready.")
        assert page.locator("#global-svg path").count()>100
        expect(page.locator("#global-svg circle")).to_have_count(0)
        expect(page.locator("#global-focus")).to_be_disabled()
        expect(page.locator("#global-layer")).to_be_disabled()
        expect(page.locator("#compare-load")).to_be_disabled()
        expect(page.locator("#trust-rows")).to_contain_text("Synthetic fixture")
        assert not model_requests
        expect(page.locator("#pop-query")).to_be_disabled()
        assert not geo_requests
        assert not nasa_requests
        assert page.evaluate("getComputedStyle(document.querySelector('.hero'),'::after').animationName") == "none"
        expect(page.locator("#map-load")).to_be_disabled()
        expect(page.locator("#archive-load")).to_be_disabled()
        with page.expect_download() as dl:
            page.locator("#report-download").click()
        with open(dl.value.path(), encoding="utf-8") as fp:
            assert json.load(fp)["mode"] == "synthetic-demo"
        page.locator("#unit").click()
        expect(page.locator("#metrics")).to_contain_text("86°F")
        page.locator("#language").click()
        expect(page.locator("html")).to_have_attribute("dir","rtl")
        expect(page.locator("#metrics")).to_contain_text("مؤشر الحرارة في الظل")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator("#language").click()
        page.locator("#query").fill("Example")
        page.locator("#search button[type=submit]").click()
        page.locator("#results button").first.click()
        expect(page.locator("#location")).to_contain_text("Example")
        expect(page.locator("#mode")).to_have_text("MODEL ESTIMATES")
        expect(page.locator("#hourly-weather tbody tr")).to_have_count(1)
        expect(page.locator("#global-svg circle")).to_have_count(2)
        expect(page.locator("#global-value")).to_have_text("86°F")
        page.locator("#global-layer").select_option("aqi")
        expect(page.locator("#global-value")).to_have_text("50 US AQI")
        page.locator("#global-focus").click()
        assert page.locator("#global-svg").get_attribute("viewBox").endswith("180 90")
        page.locator("#global-reset").click()
        expect(page.locator("#global-svg")).to_have_attribute("viewBox","0 0 720 360")
        expect(page.locator("#decision-export")).to_be_disabled()
        page.locator("#decision-topic").select_option("air")
        page.locator("#decision-build").click()
        expect(page.locator("#decision-results")).to_contain_text("Modeled estimates")
        expect(page.locator("#decision-results")).to_contain_text("Example")
        expect(page.locator("#decision-results")).to_contain_text("50 US AQI")
        assert not model_requests
        page.locator("#compare-load").click()
        expect(page.locator("#compare-status")).to_contain_text("Some model values are missing")
        expect(page.locator("#compare-rows tbody tr")).to_have_count(24)
        expect(page.locator("#compare-chart canvas")).to_have_count(1)
        expect(page.locator("#compare-coverage")).to_contain_text("24/24")
        assert set(model_requests)=={"gfs_global","icon_global","ecmwf_ifs025"}
        expect(page.locator("#trust-rows")).to_contain_text("Modeled estimate")
        assert not nasa_requests
        page.locator("#nasa-load").click()
        expect(page.locator("#nasa-status")).to_contain_text("Some NASA days or values are missing")
        expect(page.locator("#nasa-rows tbody tr")).to_have_count(2)
        expect(page.locator("#nasa-chart canvas")).to_have_count(1)
        assert len(nasa_requests)==1
        assert not geo_requests
        page.locator("#scene-load").click()
        expect(page.locator("#scene-rows")).to_contain_text("fixture-scene")
        expect(page.locator("#scene-rows tbody tr td").last).to_have_text("0")
        page.locator("#pop-query").fill("Kenya")
        page.locator("#pop-search button").click()
        page.locator("#pop-results button").first.click()
        page.locator("#pop-load").click()
        expect(page.locator("#pop-values")).to_contain_text("123,456")
        assert len(geo_requests)==3
        assert not map_requests
        page.locator("#map-load").click()
        expect(page.locator("#map-frame iframe")).to_have_count(1)
        expect(page.locator("#map-load")).to_be_disabled()
        page.locator("#archive-load").click()
        expect(page.locator("#archive-status")).to_contain_text("Some days or values are missing")
        expect(page.locator("#archive-rows tbody tr")).to_have_count(1)
        with page.expect_download() as dl:
            page.locator("#report-download").click()
        with open(dl.value.path(), encoding="utf-8") as fp:
            report = json.load(fp)
            assert report["mode"] == "modeled-estimates" and report["archive"]["summary"]["precipitation"] == 0
            assert report["nasaPower"]["rows"][0]["rain"] == 0
            assert report["sceneCatalogue"]["items"][0]["id"] == "fixture-scene"
            assert report["countryPopulation"]["iso3"] == "KEN"
            assert report["forecastComparison"]["coverage"]["comparableHours"] == 24
            assert report["forecastComparison"]["rows"][0]["spread"] == 2
            assert report["provenance"][0]["modelIssueTime"] is None
        page.unroute("https://air-quality-api.open-meteo.com/**")
        page.route("https://air-quality-api.open-meteo.com/**", lambda route: route.abort())
        page.locator("#search button[type=submit]").click()
        page.locator("#results button").first.click()
        expect(page.locator("#status")).to_have_text("Some data is unavailable.")
        page.unroute("https://api.open-meteo.com/**")
        page.route("https://api.open-meteo.com/**", lambda route: route.abort())
        page.locator("#search button[type=submit]").click()
        page.locator("#results button").first.click()
        expect(page.locator("#status")).to_contain_text("Unable to retrieve")
        expect(page.locator("#dashboard")).to_be_hidden()
        # Separate page context: opt-in only, then real offline navigation.
        offline_context=browser.new_context(viewport={"width":390,"height":844})
        offline_page=offline_context.new_page()
        offline_page.goto(BASE)
        expect(offline_page.locator("#workspace-nav a")).to_have_count(6)
        expect(offline_page.locator("#pwa-status")).to_have_text("Offline copy not enabled.")
        assert offline_page.evaluate("navigator.serviceWorker.getRegistration('/').then(r=>!r)")
        offline_page.locator("#workspace-nav a[href='#research']").click()
        expect(offline_page.locator("#workspace-nav a[href='#research']")).to_have_attribute("aria-current","location")
        offline_page.locator("#language").click()
        expect(offline_page.locator("#workspace-nav")).to_contain_text("البحث العلمي")
        offline_page.locator("#language").click()
        offline_page.locator("#pwa-enable").click()
        expect(offline_page.locator("#pwa-status")).to_contain_text("Offline workspace ready",timeout=25000)
        offline_page.wait_for_function("!!navigator.serviceWorker.controller")
        keys=offline_page.evaluate("caches.open('chi-public-shell-v26-4').then(c=>c.keys()).then(r=>r.map(x=>new URL(x.url).pathname))")
        assert "/" in keys and "/data/evidence.json" in keys
        assert all(not k.startswith(("/api/","/institution/")) for k in keys)
        offline_context.set_offline(True)
        offline_page.goto(BASE)
        expect(offline_page.locator("#connection-status")).to_contain_text("Offline")
        offline_page.locator("#demo").click()
        expect(offline_page.locator("#mode")).to_contain_text("SIMULATED")
        offline_page.locator("#evidence-load").click()
        expect(offline_page.locator("#evidence-results article")).to_have_count(11)
        offline_page.locator("#copilot-load").click()
        expect(offline_page.locator("#copilot-form")).to_be_visible()
        offline_page.locator("#copilot-mode").select_option("forecast-evaluation")
        offline_page.locator("#copilot-form button[type=submit]").click()
        expect(offline_page.locator("#copilot-status")).to_contain_text("No answer generated")
        offline_page.locator("#climate-demo").click()
        expect(offline_page.locator("#climate-metrics")).to_contain_text("12/12")
        offline_page.locator("#multi-demo").click()
        expect(offline_page.locator("#multi-coverage")).to_contain_text("12/12")
        assert "/climate-trend-core.js" in keys and "/climate-trend-workspace.js" in keys
        offline_page.locator("#trend-demo").click()
        expect(offline_page.locator("#trend-metrics")).to_contain_text("35/35")
        expect(offline_page.locator("#trend-table tbody tr")).to_have_count(35)
        assert "/environmental-scenario-core.js" in keys and "/environmental-scenario-workspace.js" in keys
        offline_page.locator("#scenario-demo").click()
        expect(offline_page.locator("#scenario-summary tbody tr")).to_have_count(4)
        expect(offline_page.locator("#scenario-mode")).to_contain_text("SYNTHETIC")
        offline_page.locator("#institution-open").click()
        expect(offline_page.locator("#institution-preview-results tbody tr")).to_have_count(4)
        offline_context.set_offline(False)
        offline_page.locator("#pwa-clear").click()
        expect(offline_page.locator("#pwa-status")).to_have_text("Offline copy not enabled.")
        assert offline_page.evaluate("caches.keys().then(k=>!k.some(x=>x.startsWith('chi-public-shell-')))")
        offline_context.close()
        assert not errors, errors
        browser.close()
    print("Browser smoke scenarios passed")
finally:
    server.terminate()
    server.wait(timeout=5)
