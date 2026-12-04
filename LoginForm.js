
// SUPABASE CONNECTION

const SUPABASE_URL = "https://rfompiprnbplunnodzys.supabase.co/rest/v1/";
const SUPABASE_KEY = "sb_publishable_SmjiijjJNTopYxtWErihQQ_Snx_CwKB";

const supabase = window.supabase.createClient(
    SUPABASE_URL,
    SUPABASE_KEY
);


// HTML ELEMENTS

const loginContainer = document.getElementById("loginContainer");
const otpContainer = document.getElementById("otpContainer");
const dashboard = document.getElementById("dashboard");

const loginForm = document.getElementById("loginForm");
const otpForm = document.getElementById("otpForm");

const message = document.getElementById("message");
const otpMessage = document.getElementById("otpMessage");

const formTitle = document.getElementById("formTitle");
const formSubtitle = document.getElementById("formSubtitle");

const loginButton = document.getElementById("loginButton");
const switchButton = document.getElementById("switchButton");
const switchText = document.getElementById("switchText");

const resendButton = document.getElementById("resendButton");
const logoutButton = document.getElementById("logoutButton");

let isRegister = false;
let registeredEmail = "";


// LOGIN AND REGISTER

loginForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    let result;

    loginButton.disabled = true;

    if (isRegister) {

        result = await supabase.auth.signUp({
            email: email,
            password: password
        });

        if (result.error) {

            message.textContent = result.error.message;
            message.style.color = "#f87171";

        } else {

            registeredEmail = email;

            loginContainer.style.display = "none";
            otpContainer.style.display = "block";

            otpMessage.textContent =
                "A verification code has been sent to your email.";

            otpMessage.style.color = "#4ade80";

        }

    } else {

        result = await supabase.auth.signInWithPassword({
            email: email,
            password: password
        });

        if (result.error) {

            message.textContent = result.error.message;
            message.style.color = "#f87171";

        } else {

            showDashboard(result.data.user);

        }

    }

    loginButton.disabled = false;

});


// EMAIL OTP VERIFICATION

otpForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const code = document.getElementById("otpCode").value;

    const { data, error } = await supabase.auth.verifyOtp({

        email: registeredEmail,
        token: code,
        type: "signup"

    });

    if (error) {

        otpMessage.textContent = error.message;
        otpMessage.style.color = "#f87171";

    } else {

        otpMessage.textContent =
            "Account verified successfully!";

        otpMessage.style.color = "#4ade80";

        showDashboard(data.user);

    }

});


// RESEND OTP

resendButton.addEventListener("click", async function() {

    const { error } = await supabase.auth.resend({

        type: "signup",
        email: registeredEmail

    });

    if (error) {

        otpMessage.textContent = error.message;
        otpMessage.style.color = "#f87171";

    } else {

        otpMessage.textContent =
            "A new verification code has been sent!";

        otpMessage.style.color = "#4ade80";

    }

});


// SWITCH LOGIN AND REGISTER

switchButton.addEventListener("click", function(event) {

    event.preventDefault();

    isRegister = !isRegister;

    if (isRegister) {

        formTitle.textContent = "Create Account";
        formSubtitle.textContent =
            "Register using your email and password.";

        loginButton.textContent = "Register";

        switchText.textContent = "Already have an account?";
        switchButton.textContent = "Login";

    } else {

        formTitle.textContent = "Welcome Back!";
        formSubtitle.textContent =
            "Please enter your account details.";

        loginButton.textContent = "Login";

        switchText.textContent = "Don't have an account?";
        switchButton.textContent = "Register";

    }

    message.textContent = "";

});


// SHOW DASHBOARD

function showDashboard(user) {

    loginContainer.style.display = "none";
    otpContainer.style.display = "none";
    dashboard.style.display = "block";

    document.getElementById("userEmail").textContent =
        user.email;

}


// LOGOUT

logoutButton.addEventListener("click", async function() {

    const { error } = await supabase.auth.signOut();

    if (error) {

        alert(error.message);

    } else {

        dashboard.style.display = "none";
        otpContainer.style.display = "none";
        loginContainer.style.display = "block";

        loginForm.reset();
        otpForm.reset();

        message.textContent = "";
        otpMessage.textContent = "";

        registeredEmail = "";

    }

});


// CHECK EXISTING SESSION

async function checkSession() {

    const { data, error } = await supabase.auth.getSession();

    if (error) {

        console.log(error.message);

    } else if (data.session) {

        showDashboard(data.session.user);

    }

}

checkSession();
