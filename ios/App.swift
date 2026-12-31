import AVFoundation
import UIKit
import WebKit

/// Shows the game full screen. Every file comes from inside the app; it never uses the network.
@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
    func application(_ application: UIApplication,
                     didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        // Plays along with the player's own music, and stays quiet when the phone is on silent.
        try? AVAudioSession.sharedInstance().setCategory(.ambient)
        return true
    }

    func application(_ application: UIApplication, configurationForConnecting session: UISceneSession,
                     options: UIScene.ConnectionOptions) -> UISceneConfiguration {
        let config = UISceneConfiguration(name: nil, sessionRole: session.role)
        config.delegateClass = SceneDelegate.self
        return config
    }
}

final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options: UIScene.ConnectionOptions) {
        guard let scene = scene as? UIWindowScene else { return }
        let window = UIWindow(windowScene: scene)
        window.rootViewController = GameController()
        window.makeKeyAndVisible()
        self.window = window
    }
}

final class GameController: UIViewController, WKScriptMessageHandler, WKNavigationDelegate, WKURLSchemeHandler {
    // A fixed private address, so progress is kept in the same place on every launch.
    private let home = URL(string: "liars://app/index.html")!
    private let night = UIColor(red: 0x3b / 255, green: 0x0f / 255, blue: 0x22 / 255, alpha: 1)
    private let kinds = ["html": "text/html", "js": "text/javascript", "webp": "image/webp", "ttf": "font/ttf", "txt": "text/plain"]
    private var web: WKWebView!

    override func loadView() {
        let config = WKWebViewConfiguration()
        config.setURLSchemeHandler(self, forURLScheme: "liars")
        config.mediaTypesRequiringUserActionForPlayback = []
        config.preferences.isTextInteractionEnabled = false
        // iPhones have no navigator.vibrate, so the same patterns go to the haptic engine.
        let shim = "navigator.vibrate = p => { webkit.messageHandlers.buzz.postMessage([].concat(p)); return true; };"
        config.userContentController.addUserScript(
            WKUserScript(source: shim, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        config.userContentController.add(self, name: "buzz")
        #if TESTING
        config.userContentController.add(self, name: "test")
        #endif

        web = WKWebView(frame: .zero, configuration: config)
        web.navigationDelegate = self
        web.allowsLinkPreview = false
        web.isOpaque = false
        web.backgroundColor = night
        web.scrollView.backgroundColor = night
        web.scrollView.isScrollEnabled = false
        web.scrollView.bounces = false
        web.scrollView.contentInsetAdjustmentBehavior = .never
        view = web
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        web.load(URLRequest(url: home))
    }

    // Hands the page its files from the www folder.
    func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
        let url = task.request.url!, www = Bundle.main.resourceURL!.appendingPathComponent("www").standardizedFileURL
        let file = www.appendingPathComponent(url.path).standardizedFileURL
        guard file.path.hasPrefix(www.path + "/"), let data = try? Data(contentsOf: file) else {
            task.didReceive(HTTPURLResponse(url: url, statusCode: 404, httpVersion: "HTTP/1.1", headerFields: nil)!)
            task.didFinish()
            return
        }
        let kind = kinds[file.pathExtension] ?? "application/octet-stream"
        task.didReceive(HTTPURLResponse(url: url, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: [
            "Content-Type": kind.hasPrefix("text") ? kind + "; charset=utf-8" : kind,
            "Content-Length": String(data.count), "Access-Control-Allow-Origin": "*"])!)
        task.didReceive(data)
        task.didFinish()
    }
    func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}

    // The pattern is on, off, on, off... in thousandths of a second. Each "on" is one tap: the longer, the firmer.
    func userContentController(_ c: WKUserContentController, didReceive message: WKScriptMessage) {
        #if TESTING
        if message.name == "test" { print("LIARS-TEST \(message.body)"); fflush(stdout); return }
        #endif
        guard let pattern = message.body as? [Double] else { return }
        var wait = 0.0
        for (i, ms) in pattern.prefix(40).enumerated() {
            if i % 2 == 0 {
                DispatchQueue.main.asyncAfter(deadline: .now() + wait / 1000) {
                    UIImpactFeedbackGenerator(style: ms < 15 ? .light : .medium).impactOccurred()
                }
            }
            wait += ms
        }
    }

    // iOS can close a page that has been in the background for long: show it again. The table was saved.
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { web.load(URLRequest(url: home)) }

    // Nothing but the game may open.
    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction,
                 decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        decisionHandler(action.request.url?.scheme == "liars" ? .allow : .cancel)
    }

    override var supportedInterfaceOrientations: UIInterfaceOrientationMask { .portrait }
    override var preferredStatusBarStyle: UIStatusBarStyle { .lightContent }
    override var preferredScreenEdgesDeferringSystemGestures: UIRectEdge { .bottom }
}
