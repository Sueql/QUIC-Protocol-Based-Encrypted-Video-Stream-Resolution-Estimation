import json
from pathlib import Path
from playwright.async_api import async_playwright

async def capture_nerd_stats(url, output_dir="data"):
    async with async_playwright() as p:
        # 浏览器配置
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--autoplay-policy=no-user-gesture-required",
                "--disable-blink-features=AutomationControlled"
            ]
        )
        
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            locale="en-US"
        )

        page = await context.new_page()
        
        # 网络监控设置
        stats_data = []
        def log_request(request):
            if "videostats" in request.url:
                stats_data.append(request.post_data_json)

        page.on("request", log_request)

        # 页面导航
        await page.goto(url, wait_until="networkidle")
        
        # 触发Stats for Nerds面板
        await page.evaluate("""() => {
            const video = document.querySelector('video');
            video.dispatchEvent(new KeyboardEvent('keydown', {
                key: 'S',
                ctrlKey: true,
                shiftKey: true
            }));
        }""")

        # 数据采集周期
        await page.wait_for_timeout(10000)  # 采集10秒数据
        
        # 保存JSON文件
        output_path = Path(output_dir) / "stats_for_nerds.json"
        with open(output_path, 'w') as f:
            json.dump(stats_data, f, indent=2)

        await browser.close()

# 使用示例
#asyncio.run(capture_nerd_stats("https://www.youtube.com/watch?v=your_video_id"))