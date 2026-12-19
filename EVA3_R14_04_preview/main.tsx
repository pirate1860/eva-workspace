import React from "react";
import {createRoot} from "react-dom/client";
import {Workspace} from "./Workspace";
import "./workspace.css";
import "./mount.css";
const root=document.getElementById("root");
if(!root)throw new Error("Missing mount root");
createRoot(root).render(<Workspace/>);
